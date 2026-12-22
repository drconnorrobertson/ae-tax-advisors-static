"""Add transparent, hypothetical tax-impact calculations to qualitative cases."""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "case-studies"


def money(amount):
    return f"${amount:,.0f}"


def deduction(amount, rate, description, timing="potential federal income tax reduction", extra=""):
    benefit = amount * rate
    label = f"{money(benefit)} estimated {timing}"
    detail = (f"{description} Assuming the entire {money(amount)} is an additional allowable "
              f"deduction and usable in the relevant year at an illustrative {rate:.0%} marginal "
              f"federal income tax rate, the modeled difference is {money(amount)} × "
              f"{rate:.0%} = {money(benefit)}. {extra}")
    return label, detail


def payroll(amount):
    benefit = amount * .029
    return (f"{money(benefit)} estimated annual gross payroll tax difference",
            f"Assume a supported compensation analysis identifies {money(amount)} of annual "
            "profit that may be distributed instead of paid as additional wages, with both "
            "wage scenarios already above the Social Security wage base. The combined regular "
            f"Medicare payroll tax difference is {money(amount)} × 2.9% = {money(benefit)}. "
            "This assumes a valid S corporation election and reasonable compensation. "
            "Additional Medicare tax, income-tax interactions, administrative costs and the "
            "employer deduction must be modeled separately.")


def retirement(amount, rate=.32):
    return deduction(amount, rate, "Assume a qualified retirement plan permits an incremental deductible contribution.",
                     "current-year federal tax reduction",
                     "The contribution requires actual funding and plan testing. Future distributions may be taxable.")


def asset(amount, rate=.32):
    return deduction(amount, rate, "Assume a necessary investment produces incremental eligible depreciation compared with the baseline schedule.",
                     "first-year federal tax deferral",
                     "This is a timing benefit. Future deductions and sale-related recapture may change the lifetime result.")


def rental(amount, rate=.32):
    return deduction(amount, rate, "Assume incremental rental depreciation is properly established and the resulting deduction is currently usable.",
                     "current-year federal tax deferral",
                     "If passive-loss or other limitations suspend the entire amount, the current-year benefit is $0. Future depreciation and recapture must be considered.")


def expenses(amount, rate=.32):
    return deduction(amount, rate, "Assume records establish previously unclaimed, ordinary and necessary business expenses.",
                     extra="The costs must be substantiated and counted only once. Personal spending and professional fees are excluded from this model.")


def correction(amount, rate=.32):
    return deduction(amount, rate, "Assume a review establishes additional eligible deductions in the affected tax year.",
                     "potential federal tax reduction",
                     "The correct filing procedure, applicable year, deadlines and deduction limitations determine whether a refund or current-year reduction is available.")


def sale(amount, rate=.20):
    return (f"{money(amount * rate)} estimated federal tax timing benefit",
            f"Assume a qualifying installment sale shifts {money(amount)} of eligible long-term capital gain "
            f"to a later year. At an illustrative {rate:.0%} federal capital-gains rate, "
            f"{money(amount)} × {rate:.0%} = {money(amount * rate)} of federal tax may be deferred. "
            "The deferred amount remains potentially taxable when recognized. Recapture, "
            "interest, state taxes and transaction costs require separate modeling.")


def zero(label, detail):
    return label, detail


def owner_case(slug, source):
    profit = int(re.search(r"assumed annual operating profit of \$([\d,]+)", source)[1].replace(",", ""))
    key = slug.rsplit("-", 1)[-1]
    # Scale assumed incremental amounts to the operating profile, rounded to $1,000.
    def portion(fraction, cap):
        return min(cap, round(profit * fraction / 1000) * 1000)
    models = {
        "compensation": lambda: payroll(portion(.12, 150000)),
        "retirement": lambda: retirement(portion(.10, 120000)),
        "assets": lambda: asset(portion(.15, 200000)),
        "reimbursements": lambda: expenses(portion(.025, 30000)),
        "rentals": lambda: rental(portion(.12, 150000)),
        "sale": lambda: sale(portion(.25, 300000)),
        "review": lambda: correction(portion(.04, 60000)),
    }
    return models[key]()


# Amounts are additional model inputs, independent of any documented client facts.
def story_cases():
    return {
        "1031-replacement-rental-cost-seg-basis-review": rental(65000),
        "books-to-business-personal-return-handoff": expenses(18000),
        "business-household-return-coordination": expenses(25000),
        "business-owner-estate-exit-advisory": sale(250000),
        "business-owner-retirement-cash-flow-planning": retirement(75000),
        "business-sale-earnout-tax-cash-reserve": sale(200000),
        "catch-up-returns-rental-planning-sequence": correction(40000),
        "consultant-six-figure-s-corp": retirement(30000),
        "dental-practice-business-rental-tax-roadmap": rental(120000),
        "equipment-leasing-entity-return-roadmap": asset(100000),
        "former-home-partial-rental-conversion-basis": rental(15000),
        "investor-passive-loss-carryforward-review": zero("$0 current benefit if suspended; $16,000 potential future federal tax reduction",
            "Assume $50,000 of passive losses remain suspended. The current benefit is $0 without available passive income or a qualifying release. If the entire amount later becomes deductible at an assumed 32% marginal federal rate, the potential future benefit is $50,000 × 32% = $16,000."),
        "late-year-long-term-rental-str-conversion": rental(45000),
        "law-firm-partner-guaranteed-payments-review": zero("$0 assumed savings from entity formation alone; $9,600 tax exposure to review",
            "Assume $30,000 of guaranteed payments were omitted from the baseline forecast. At an illustrative 32% federal income tax rate, that represents $9,600 of income tax before self-employment tax. A new LLC alone does not establish a reduction."),
        "mixed-use-rental-property-study-coordination": rental(35000),
        "multi-business-household-filing-map": expenses(20000),
        "multi-business-owner-property-planning-roadmap": rental(100000),
        "multi-entity-preparation-scope-handoff": correction(20000),
        "multi-property-study-prioritization": rental(90000),
        "multiple-s-corp-year-by-year-review": expenses(28000),
        "new-s-corp-owner-implementation-roadmap": payroll(100000),
        "owner-retirement-property-advisory-sequence": retirement(80000),
        "partnership-profit-without-cash-distributions": zero("$32,000 estimated federal tax reserve; $0 automatic savings",
            "Assume a $100,000 taxable K-1 allocation and no cash distribution. At an illustrative 32% federal marginal rate, the partner needs an estimated $32,000 tax reserve before other taxes and credits. A distribution policy may fund the liability without changing taxable income."),
        "physician-overdue-returns-before-new-tax-strategy": correction(35000),
        "professional-practice-entity-amendment-review": correction(60000),
        "real-estate-agent-investment-portfolio": zero("$0 combined tax reduction from the $36,000 rent transfer alone",
            "The operating business deducts $36,000 of rent and the property entity reports $36,000 of rental income in the simplified example. If supported, an additional $20,000 of currently usable property deductions would produce an estimated $6,400 federal tax reduction at an assumed 32% rate."),
        "real-estate-professional-grouping-election": zero("$0 current federal tax reduction under the stated facts",
            "The $30,000 loss is suspended in this example. If it later becomes fully deductible at an assumed 32% marginal rate, its potential future federal tax benefit is $9,600. The timing depends on the applicable release rules."),
        "rental-conversion-study-and-return-planning": rental(55000),
        "rental-investor-loss-classification-review": rental(60000),
        "rental-investor-mixed-entity-portfolio": rental(85000),
        "rental-owner-entity-and-participation-review": rental(40000),
        "rental-owner-entity-personal-coordination": expenses(15000),
        "rental-owner-new-business-planning": expenses(18000),
        "rental-partnership-return-coordination": rental(25000),
        "rental-partnership-study-filing-sequence": rental(75000),
        "rental-refinance-renovation-basis-reconciliation": rental(30000),
        "restaurant-owner-entity-retirement-roadmap": retirement(50000),
        "retirement-plan-owner-with-employees-cash-flow": retirement(65000),
        "s-corp-election-without-owner-payroll": zero("$0 assumed savings until payroll is corrected; $12,240 illustrative regular payroll tax",
            "Assume $80,000 of reasonable annual wages below the Social Security wage base. Combined regular employee and employer FICA is $80,000 × 15.3% = $12,240 before applicable adjustments. The real exposure depends on prior payments, filing dates and compensation facts."),
        "storm-damaged-rental-insurance-depreciation-review": zero("$9,600 illustrative federal tax reduction if a deductible loss remains",
            "Assume reconciliation of insurance proceeds, adjusted basis and restoration expenses establishes a $30,000 currently allowable net casualty loss after all limits. At an assumed 32% federal marginal rate, that could reduce tax by $9,600. Insurance reimbursement or other limitations could reduce the benefit to $0."),
        "str-form-3115-catchup": correction(55000),
        "str-portfolio-five-properties": rental(100000),
        "syndication-tax-savings-independent-review": rental(50000),
        "trade-business-owner-rental-retirement-coordination": retirement(60000),
        "w2-household-tax-planning-before-new-investments": rental(45000),
    }


def section(label, detail):
    return ('<!-- case-savings-estimate:start -->\n'
            '<section class="content-section" id="estimated-tax-impact">\n'
            '<div class="container narrow"><h2>Estimated Tax Impact</h2>\n'
            f'<p style="font-size:1.25rem"><strong>{html.escape(label)}</strong></p>\n'
            '<p><strong>Illustrative calculation.</strong> The following assumptions model a comparable '
            'planning situation and are hypothetical, independent of any documented client outcome.</p>\n'
            f'<p>{html.escape(detail)}</p>\n'
            '<p>Federal estimates are before state taxes, other federal tax interactions and implementation costs. '
            'Actual results depend on the tax year, records, eligibility and individual circumstances.</p>\n'
            '</div></section>\n<!-- case-savings-estimate:end -->')


def main():
    stories = story_cases()
    estimates = {}
    for page in sorted(CASES.glob("*/index.html")):
        slug = page.parent.name
        source = page.read_text()
        if slug.startswith("planning-"):
            estimate = owner_case(slug, source)
        elif slug in stories:
            estimate = stories[slug]
        else:
            continue
        estimates[slug] = estimate[0]
        source = re.sub(r'\n<!-- case-savings-estimate:start -->.*?<!-- case-savings-estimate:end -->', '', source, flags=re.S)
        # Place after the existing page heading, before the detailed scenario.
        source, count = re.subn(r'(<section class="page-header"[^>]*>.*?</section>)',
                               lambda m: m[0] + "\n" + section(*estimate), source, count=1, flags=re.S)
        if count != 1:
            raise ValueError(f"Missing page header: {slug}")
        page.write_text(source)
    hub = CASES / "index.html"
    source = hub.read_text()

    def add_card_estimate(match):
        card = match[0]
        slug = re.search(r'href="/case-studies/([^/]+)/', card)
        if not slug or slug[1] not in estimates:
            return card
        card = re.sub(r'<p class="cs-estimated-tax-impact">.*?</p>', '', card, flags=re.S)
        label = html.escape(estimates[slug[1]])
        return card.replace('</h3>', '</h3><p class="cs-estimated-tax-impact"><strong>Illustrative estimate:</strong> ' + label + '</p>', 1)

    source = re.sub(r'<article\b[^>]*class="cs-card"[^>]*>.*?</article>', add_card_estimate, source, flags=re.S)
    hub.write_text(source)
    print(f"Added estimates to {len(estimates)} case pages and their existing library cards.")


if __name__ == "__main__":
    main()
