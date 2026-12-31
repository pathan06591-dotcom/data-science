# Run from the last notebook cell: builds the Excel dashboard and the manager summary.
from openpyxl import Workbook
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from docx import Document
from docx.shared import Pt, Inches

total = dlv.net_revenue.sum()
rate = 100 * shipped.returned.mean()
wb = Workbook(); ws = wb.active; ws.title = "Dashboard"
data = wb.create_sheet("Data")
ws["A1"] = "Retail dashboard: January 2025 to June 2026"; ws["A1"].font = Font(size=18, bold=True)
for col, (label, value, fmt) in zip("ADGJ", [("Net revenue (INR)", total, "#,##0"), ("Delivered orders", len(dlv), "#,##0"),
        ("Return rate", rate / 100, "0.0%"), ("Segmented customers", len(rfm), "#,##0")]):
    ws[f"{col}3"] = label; ws[f"{col}4"] = value; ws[f"{col}4"].number_format = fmt
    ws[f"{col}4"].font = Font(size=16, bold=True, color="1F4E78"); ws.merge_cells(f"{col}4:{chr(ord(col)+1)}4")
    ws[f"{col}4"].alignment = Alignment(horizontal="left")
for c in "ABCDEFGHIJKL": ws.column_dimensions[c].width = 13

monthly = dlv.groupby(dlv.order_date.dt.strftime("%Y-%m")).agg(revenue=("net_revenue", "sum"), orders=("order_id", "count"))
ret = results["Q3a"][["category", "return_rate_pct"]]
seg = segments.reset_index()[["segment", "customers", "total_revenue"]]
def put(df, col):
    for j, h in enumerate(df.columns):
        cell = data.cell(1, col + j, h); cell.font = Font(bold=True)
        data.column_dimensions[cell.column_letter].width = 18
        for i, v in enumerate(df[h], 2): data.cell(i, col + j, v.item() if hasattr(v, "item") else v)
put(monthly.reset_index().rename(columns={"order_date": "month"}), 1); put(ret, 5); put(seg, 8)
def chart(kind, title, col, label_col, n, anchor):
    c = kind(); c.title = title; c.width, c.height = 11.5, 6.5; c.legend = None
    c.add_data(Reference(data, min_col=col, min_row=1, max_row=n + 1), titles_from_data=True)
    c.set_categories(Reference(data, min_col=label_col, min_row=2, max_row=n + 1))
    for s in c.series: s.smooth = False
    c.x_axis.delete = False; c.y_axis.delete = False; ws.add_chart(c, anchor)
chart(LineChart, "Monthly net revenue (INR)", 2, 1, len(monthly), "A6")
chart(LineChart, "Monthly delivered orders", 3, 1, len(monthly), "G6")
chart(BarChart, "Return rate % by category", 6, 5, len(ret), "A20")
chart(BarChart, "Customers by segment", 9, 8, len(seg), "G20")
ws.print_area = "A1:L33"; ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1
ws.sheet_properties.pageSetUpPr.fitToPage = True
SAMPLE = (RAW / "SAMPLE_DATA.txt").exists()
if SAMPLE: ws["A2"] = "SAMPLE (synthetic) data, not real company figures"; ws["A2"].font = Font(bold=True, color="C00000")
wb.save(OUT / "dashboard.xlsx")

doc = Document()
for s in doc.sections: s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(0.8)
doc.styles["Normal"].font.size = Pt(11)
doc.add_heading("Manager summary: sales, returns and lost customers", 1)
doc.add_paragraph(f"January 2025 to June 2026: net revenue INR {total:,.0f} from {len(dlv):,} delivered orders. "
                  f"Return rate {rate:.1f}%.")
if SAMPLE: doc.add_paragraph("Note: based on SAMPLE (synthetic) data, not real company figures.")
worst = ret.iloc[0]; lapsing = segments.loc["Lapsing"]
doc.add_heading("Three findings", 2)
for t in [f"Sales are uneven: the best month was {m.idxmax()} (INR {m.max():,.0f}) and the weakest {m.idxmin()} (INR {m.min():,.0f}).",
          f"{worst.category} has the most returns: {worst.return_rate_pct:.1f} of every 100 shipped orders come back.",
          f"{y.mean():.0%} of customers who had bought by March 2026 did not buy from April to June 2026."]:
    doc.add_paragraph(t, style="List Number")
doc.add_heading("Three actions", 2)
for t in [f"Record why {worst.category} items are returned and fix the top two reasons.",
          f"Send a win-back offer to the {int(lapsing.customers):,} customers in the Lapsing group, keeping some back as a comparison group.",
          "Each month, contact the customers the model ranks as most likely to leave, and check how many stay."]:
    doc.add_paragraph(t, style="List Number 2")
doc.add_heading("One limitation", 2)
doc.add_paragraph(f"The churn prediction is {quality}, not certain. We have no information on complaints, delivery delays or "
                  "competitors, so use the scores to set priorities, not to decide about any one customer.")
doc.save(OUT / "manager_summary.docx")
print("Saved outputs/dashboard.xlsx and outputs/manager_summary.docx")
