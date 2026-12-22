-- ============================================================================
-- গৃহস্থী ওএস Core Finance Engine (CFE)
-- Double-Entry Accounting, GWD Utility Allocation, Escrow, Payroll,
-- Procurement AP/BG Bridge & Bangladesh Statutory Tax (TDS/VAT)
-- PostgreSQL 15+
--
-- Relationships:
--   * House / Rooms (p1)   -> Leases, Rent Invoices, GWD Splits, Staff Payroll
--   * Procurement (proc.*) -> Agreements, Work Orders, Bank Guarantees, Vendor AP
--   * LCGC (lcgc/)         -> Escrow rules, 14-day refund SLA, TDS (ITA 2023)
--
-- Design invariants:
--   * Money is NUMERIC(18,2), never float. Default currency: BDT.
--   * Posted journal entries are immutable; corrections use reversing entries.
--   * Every posted journal entry enforces SUM(debit) = SUM(credit).
--   * SHA-256 hash chaining on receipts and posted journal entries.
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS cfe;
SET search_path = cfe, public;

CREATE TYPE account_type     AS ENUM ('asset','liability','equity','revenue','expense');
CREATE TYPE entry_status     AS ENUM ('draft','posted','reversed');
CREATE TYPE pay_channel      AS ENUM ('bkash','nagad','rocket','sslcommerz','bank_eft','cash','adjustment');
CREATE TYPE invoice_status   AS ENUM ('draft','issued','partial','paid','overdue','void');
CREATE TYPE escrow_tx_type   AS ENUM ('deposit_in','deduction','refund_out');
CREATE TYPE tax_type         AS ENUM ('tds_rent','tds_vendor','vat_vendor','stamp_duty');

-- ============================================================================
-- 1. CHART OF ACCOUNTS & FISCAL PERIODS
-- ============================================================================

CREATE TABLE accounts (
    id              BIGSERIAL PRIMARY KEY,
    code            TEXT UNIQUE NOT NULL,          -- e.g. '1010', '2100', '4010'
    name            TEXT NOT NULL,
    type            account_type NOT NULL,
    parent_code     TEXT REFERENCES accounts(code),
    is_escrow_ring  BOOLEAN NOT NULL DEFAULT FALSE, -- Statutory tenant deposit ring-fence
    is_system       BOOLEAN NOT NULL DEFAULT TRUE,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE fiscal_periods (
    id              BIGSERIAL PRIMARY KEY,
    period_code     TEXT UNIQUE NOT NULL,          -- e.g. '2026-12'
    start_date      DATE NOT NULL,
    end_date        DATE NOT NULL,
    is_closed       BOOLEAN NOT NULL DEFAULT FALSE,
    closed_by       TEXT,
    closed_at       timestamptz,
    CHECK (end_date >= start_date)
);

-- ============================================================================
-- 2. DOUBLE-ENTRY GENERAL LEDGER (IMMUTABLE ONCE POSTED)
-- ============================================================================

CREATE TABLE journal_entries (
    id              BIGSERIAL PRIMARY KEY,
    journal_no      TEXT UNIQUE NOT NULL,          -- CFE-JE-2026-00001
    entry_date      DATE NOT NULL,
    period_code     TEXT NOT NULL REFERENCES fiscal_periods(period_code),
    source_module   TEXT NOT NULL,                 -- 'rent','gwd','payroll','procurement','escrow','tax','manual'
    source_ref      TEXT,                          -- e.g. 'STFL-RCP-2026-08421' or 'WO-2026-004'
    memo            TEXT NOT NULL,
    status          entry_status NOT NULL DEFAULT 'draft',
    reverses_id     BIGINT REFERENCES journal_entries(id),
    prev_hash       TEXT,
    entry_hash      TEXT,
    posted_by       TEXT,
    posted_at       timestamptz,
    created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE journal_lines (
    id              BIGSERIAL PRIMARY KEY,
    journal_id      BIGINT NOT NULL REFERENCES journal_entries(id) ON DELETE CASCADE,
    line_no         SMALLINT NOT NULL,
    account_code    TEXT NOT NULL REFERENCES accounts(code),
    unit_code       TEXT,                          -- e.g. 'RM-01'..'RM-08' for room P&L
    party_type      TEXT,                          -- 'tenant','vendor','staff','utility','tax_authority'
    party_ref       TEXT,
    debit           NUMERIC(18,2) NOT NULL DEFAULT 0 CHECK (debit >= 0),
    credit          NUMERIC(18,2) NOT NULL DEFAULT 0 CHECK (credit >= 0),
    currency        CHAR(3) NOT NULL DEFAULT 'BDT',
    description     TEXT,
    CHECK ((debit > 0 AND credit = 0) OR (credit > 0 AND debit = 0)),
    UNIQUE (journal_id, line_no)
);

CREATE INDEX jl_account_ix ON journal_lines (account_code);
CREATE INDEX jl_unit_ix    ON journal_lines (unit_code);

-- Enforce balanced double-entry on posting
CREATE OR REPLACE FUNCTION cfe.trg_enforce_balanced_journal()
RETURNS TRIGGER AS $$
DECLARE
    v_debit  NUMERIC(18,2);
    v_credit NUMERIC(18,2);
BEGIN
    IF NEW.status = 'posted' AND OLD.status <> 'posted' THEN
        SELECT COALESCE(SUM(debit),0), COALESCE(SUM(credit),0)
        INTO v_debit, v_credit
        FROM cfe.journal_lines WHERE journal_id = NEW.id;

        IF v_debit <= 0 OR v_debit <> v_credit THEN
            RAISE EXCEPTION 'Unbalanced journal entry %: debit=% credit=%', NEW.journal_no, v_debit, v_credit;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER enforce_balanced_journal
BEFORE UPDATE ON cfe.journal_entries
FOR EACH ROW EXECUTE FUNCTION cfe.trg_enforce_balanced_journal();

-- ============================================================================
-- 3. HOUSE / ROOMS, RENT INVOICES & SHA-256 RECEIPTS (p1 BRIDGE)
-- ============================================================================

CREATE TABLE units (
    id              BIGSERIAL PRIMARY KEY,
    unit_code       TEXT UNIQUE NOT NULL,          -- 'RM-01'..'RM-08'
    label           TEXT NOT NULL,
    nominal_rent    NUMERIC(18,2) NOT NULL DEFAULT 0,
    is_revenue_unit BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE rent_invoices (
    id              BIGSERIAL PRIMARY KEY,
    invoice_no      TEXT UNIQUE NOT NULL,
    unit_code       TEXT NOT NULL REFERENCES units(unit_code),
    tenant_name     TEXT NOT NULL,
    period_code     TEXT NOT NULL REFERENCES fiscal_periods(period_code),
    base_rent       NUMERIC(18,2) NOT NULL DEFAULT 0,
    gwd_share       NUMERIC(18,2) NOT NULL DEFAULT 0,
    service_fee     NUMERIC(18,2) NOT NULL DEFAULT 0,
    adjustments     NUMERIC(18,2) NOT NULL DEFAULT 0,
    total_due       NUMERIC(18,2) GENERATED ALWAYS AS (base_rent + gwd_share + service_fee + adjustments) STORED,
    amount_paid     NUMERIC(18,2) NOT NULL DEFAULT 0,
    status          invoice_status NOT NULL DEFAULT 'issued',
    due_date        DATE NOT NULL,
    journal_id      BIGINT REFERENCES journal_entries(id),
    created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE payment_receipts (
    id              BIGSERIAL PRIMARY KEY,
    receipt_no      TEXT UNIQUE NOT NULL,          -- STFL-RCP-2026-08421
    invoice_id      BIGINT REFERENCES rent_invoices(id),
    unit_code       TEXT REFERENCES units(unit_code),
    payer_name      TEXT NOT NULL,
    amount          NUMERIC(18,2) NOT NULL CHECK (amount > 0),
    channel         pay_channel NOT NULL,
    external_ref    TEXT,                          -- bKash TrxID / SSLCommerz val_id
    sha256_seal     TEXT NOT NULL,                 -- Verifiable receipt hash (ICT Act 2006)
    reconciled      BOOLEAN NOT NULL DEFAULT FALSE,
    journal_id      BIGINT REFERENCES journal_entries(id),
    paid_at         timestamptz NOT NULL DEFAULT now()
);

-- ============================================================================
-- 4. GWD UTILITY BUILD (GAS + WASA + DPDC) & ALLOCATION
-- ============================================================================

CREATE TABLE utility_bills (
    id              BIGSERIAL PRIMARY KEY,
    period_code     TEXT NOT NULL REFERENCES fiscal_periods(period_code),
    gas_amount      NUMERIC(18,2) NOT NULL DEFAULT 0,
    wasa_amount     NUMERIC(18,2) NOT NULL DEFAULT 0,
    dpdc_amount     NUMERIC(18,2) NOT NULL DEFAULT 0,
    total_amount    NUMERIC(18,2) GENERATED ALWAYS AS (gas_amount + wasa_amount + dpdc_amount) STORED,
    split_method    TEXT NOT NULL DEFAULT 'occupied_rooms', -- 'equal','occupied_rooms','metered'
    journal_id      BIGINT REFERENCES journal_entries(id),
    recorded_at     timestamptz NOT NULL DEFAULT now(),
    UNIQUE (period_code)
);

CREATE TABLE utility_allocations (
    id              BIGSERIAL PRIMARY KEY,
    utility_bill_id BIGINT NOT NULL REFERENCES utility_bills(id) ON DELETE CASCADE,
    unit_code       TEXT NOT NULL REFERENCES units(unit_code),
    gas_share       NUMERIC(18,2) NOT NULL DEFAULT 0,
    wasa_share      NUMERIC(18,2) NOT NULL DEFAULT 0,
    dpdc_share      NUMERIC(18,2) NOT NULL DEFAULT 0,
    total_share     NUMERIC(18,2) GENERATED ALWAYS AS (gas_share + wasa_share + dpdc_share) STORED,
    is_house_absorbed BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (utility_bill_id, unit_code)
);

-- ============================================================================
-- 5. STATUTORY ESCROW & STAFF PAYROLL (LCGC + JEBON/DULAL BRIDGE)
-- ============================================================================

CREATE TABLE escrow_ledger (
    id              BIGSERIAL PRIMARY KEY,
    unit_code       TEXT NOT NULL REFERENCES units(unit_code),
    tenant_name     TEXT NOT NULL,
    tx_type         escrow_tx_type NOT NULL,
    amount          NUMERIC(18,2) NOT NULL CHECK (amount > 0),
    refund_due_date DATE,                          -- 14-day statutory SLA per LCGC
    evidence_ref    TEXT,                          -- Required for deductions
    journal_id      BIGINT REFERENCES journal_entries(id),
    recorded_at     timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE staff_payroll (
    id              BIGSERIAL PRIMARY KEY,
    staff_name      TEXT NOT NULL,                 -- e.g. 'Jebon', 'Dulal'
    role            TEXT NOT NULL,                 -- 'caretaker','manager','security'
    period_code     TEXT NOT NULL REFERENCES fiscal_periods(period_code),
    gross_salary    NUMERIC(18,2) NOT NULL CHECK (gross_salary >= 0),
    advance_deduct  NUMERIC(18,2) NOT NULL DEFAULT 0,
    room_benefit    NUMERIC(18,2) NOT NULL DEFAULT 0,
    net_payable     NUMERIC(18,2) GENERATED ALWAYS AS (gross_salary - advance_deduct - room_benefit) STORED,
    paid_channel    pay_channel,
    paid_at         timestamptz,
    journal_id      BIGINT REFERENCES journal_entries(id),
    UNIQUE (staff_name, period_code)
);

-- ============================================================================
-- 6. PROCUREMENT AP, RETENTION, BANK GUARANTEES & STATUTORY TAX (proc.* + LCGC)
-- ============================================================================

CREATE TABLE vendor_bills (
    id              BIGSERIAL PRIMARY KEY,
    bill_no         TEXT UNIQUE NOT NULL,
    vendor_id       BIGINT,                        -- References proc.vendors(id)
    work_order_id   BIGINT,                        -- References proc.work_orders(id)
    vendor_name     TEXT NOT NULL,
    gross_amount    NUMERIC(18,2) NOT NULL CHECK (gross_amount > 0),
    tds_amount      NUMERIC(18,2) NOT NULL DEFAULT 0,
    vat_withheld    NUMERIC(18,2) NOT NULL DEFAULT 0,
    retention_held  NUMERIC(18,2) NOT NULL DEFAULT 0,
    net_payable     NUMERIC(18,2) GENERATED ALWAYS AS (gross_amount - tds_amount - vat_withheld - retention_held) STORED,
    status          invoice_status NOT NULL DEFAULT 'issued',
    due_date        DATE NOT NULL,
    journal_id      BIGINT REFERENCES journal_entries(id),
    created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE tax_withholding (
    id              BIGSERIAL PRIMARY KEY,
    tax_kind        tax_type NOT NULL,
    statute_ref     TEXT NOT NULL,                 -- e.g. 'Income Tax Act 2023', 'Stamp Act 1899'
    source_ref      TEXT NOT NULL,
    taxable_amount  NUMERIC(18,2) NOT NULL,
    rate_pct        NUMERIC(5,2) NOT NULL,
    tax_amount      NUMERIC(18,2) NOT NULL,
    challan_no      TEXT,
    deposited_at    timestamptz,
    journal_id      BIGINT REFERENCES journal_entries(id),
    created_at      timestamptz NOT NULL DEFAULT now()
);

-- ============================================================================
-- 7. RECONCILIATION & APPEND-ONLY AUDIT LOG
-- ============================================================================

CREATE TABLE bank_reconciliations (
    id              BIGSERIAL PRIMARY KEY,
    account_code    TEXT NOT NULL REFERENCES accounts(code),
    period_code     TEXT NOT NULL REFERENCES fiscal_periods(period_code),
    statement_bal   NUMERIC(18,2) NOT NULL,
    ledger_bal      NUMERIC(18,2) NOT NULL,
    variance        NUMERIC(18,2) GENERATED ALWAYS AS (statement_bal - ledger_bal) STORED,
    reconciled_by   TEXT NOT NULL,
    reconciled_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE audit_log (
    id              BIGSERIAL PRIMARY KEY,
    entity          TEXT NOT NULL,
    entity_id       BIGINT,
    action          TEXT NOT NULL,
    actor           TEXT NOT NULL,
    at              timestamptz NOT NULL DEFAULT now(),
    payload         JSONB
);

-- ============================================================================
-- 8. REPORTING VIEWS
-- ============================================================================

CREATE OR REPLACE VIEW v_trial_balance AS
SELECT
    a.code,
    a.name,
    a.type,
    COALESCE(SUM(l.debit), 0)  AS total_debit,
    COALESCE(SUM(l.credit), 0) AS total_credit,
    COALESCE(SUM(l.debit), 0) - COALESCE(SUM(l.credit), 0) AS net_balance
FROM accounts a
LEFT JOIN journal_lines l ON l.account_code = a.code
LEFT JOIN journal_entries j ON j.id = l.journal_id AND j.status = 'posted'
GROUP BY a.code, a.name, a.type
ORDER BY a.code;

CREATE OR REPLACE VIEW v_room_pnl AS
SELECT
    l.unit_code,
    SUM(CASE WHEN a.type = 'revenue' THEN l.credit - l.debit ELSE 0 END) AS revenue,
    SUM(CASE WHEN a.type = 'expense' THEN l.debit - l.credit ELSE 0 END) AS expense,
    SUM(CASE WHEN a.type = 'revenue' THEN l.credit - l.debit ELSE 0 END)
      - SUM(CASE WHEN a.type = 'expense' THEN l.debit - l.credit ELSE 0 END) AS net_income
FROM journal_lines l
JOIN accounts a ON a.code = l.account_code
JOIN journal_entries j ON j.id = l.journal_id AND j.status = 'posted'
WHERE l.unit_code IS NOT NULL
GROUP BY l.unit_code
ORDER BY l.unit_code;
