# AI Procurement Advisor — Product Backlog

Draft for group review

The proposed scope is one product category and supplier quotation comparison for small and medium-sized wholesalers. Priorities are provisional.

## Prioritized backlog

| Rank | Feature | Priority |
|---:|---|---|
| 1 | Purchase requirements | Must |
| 2 | Quotation upload | Must |
| 3 | Quotation extraction | Must |
| 4 | Data review and correction | Must |
| 5 | Supplier ranking | Must |
| 6 | Comparison table | Should |
| 7 | Source reference | Should |
| 8 | Recommendation explanation | Should |
| 9 | Scenario comparison | Could |
| 10 | Export results | Could |

## Top five user stories

### 1. Purchase requirements

As a purchasing manager, I want to enter the product, quantity, deadline and priority so that the system can compare quotations against my requirements.

**Acceptance criteria**

- The product name is required. Quantity and deadline must be positive integers.
- Submitted values appear in the requirement summary.

### 2. Quotation upload

As a purchasing officer, I want to upload supplier quotations so that I can prepare them for comparison.

**Acceptance criteria**

- The interface accepts CSV, XLSX and PDF files and displays their names.
- If no file is uploaded, the interface explains that quotations are needed for comparison.

### 3. Quotation extraction

As a purchasing officer, I want the system to extract key fields from quotations so that I can review them without retyping every value.

**Acceptance criteria**

- For the supported sample formats, extract supplier, product, unit price, shipping per unit, lead time and payment terms.
- Mark missing fields for review.

### 4. Data review and correction

As a purchasing officer, I want to review and correct extracted fields so that the ranking uses verified values.

**Acceptance criteria**

- Show extracted values in an editable table.
- Flag missing or negative costs and invalid lead times before ranking.

### 5. Supplier ranking

As a purchasing manager, I want to rank eligible suppliers by cost or delivery speed so that I can identify a suitable option.

**Acceptance criteria**

- Total cost equals (unit price + shipping per unit) × quantity.
- Exclude suppliers that miss the deadline and rank the remaining suppliers by the selected priority.
- If no supplier qualifies, show a clear message.

## Scope notes

The current homepage supports requirements and file upload. Extraction, editing and ranking are planned features. Start with the sample quotation format and confirm PDF and spreadsheet coverage with the team.
