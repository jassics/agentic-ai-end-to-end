"""Printable participant workbook for the one-day workshop (A4)."""
import weasyprint

def table(head, rows=6, first=None):
    h = "".join(f"<th>{x}</th>" for x in head)
    body = ""
    for i in range(len(first) if first else rows):
        body += "<tr>" + "".join(f"<td>{first[i] if first and j == 0 else ''}</td>" for j in range(len(head))) + "</tr>"
    return f"<table><tr>{h}</tr>{body}</table>"

def lines(q, n=3):
    return f"<p class='q'>{q}</p>" + "<div class='l'></div>" * n

def page(num, title, time, goal, body):
    return f"<section><div class='ey'>Exercise {num} · {time}</div><h1>{title}</h1><p class='g'>{goal}</p>{body}</section>"

pages = [
 """<section><div class='ey'>Participant workbook</div><h1>Agentic AI, End to End: one-day workshop</h1>
 <p class='g'>One table, one industry, one agent. Carry the same agent through all seven exercises and finish with a decision.</p>
 <p><b>Table:</b> ______________ &nbsp; <b>Industry:</b> HR / Banking / Loan origination / E-commerce / Fintech / Healthcare / our own</p>"""
 + lines("The agent, in one sentence (who it serves, what it does):", 2) + lines("The business measure it should move, and today's value:", 2)
 + "<p class='q'>Ground rules</p><ul><li>Assume the model can be fooled. Ask what happens next.</li><li>Test only systems you own or are authorised to test.</li><li>Use invented data. Put no customer, employee or patient data on these sheets.</li></ul>"
 + table(["Role at this table", "Name"], first=["Product", "Engineering", "Security", "Risk / legal", "Business owner"]) + "</section>",
 page(1, "Agent or not?", "45 minutes", "List every step. Decide which truly need a model to choose what happens next.",
      table(["Step", "Known in advance? (Y/N)", "Code / one model call / agent", "How success is checked"], 9)
      + lines("Decision and reason:", 3)),
 page(2, "Action matrix", "45 minutes", "Set autonomy per action: L0 assist, L1 suggest, L2 act with approval, L3 act within limits, L4 open.",
      table(["Action / tool", "Effect (read, write, send, money, destructive)", "Reversible?", "Level", "Limit or condition", "Whose authority"], 10)
      + lines("The one action we will never give it:", 2)),
 page(3, "Token and cost budget", "45 minutes", "Predict first, then change one number in Lab 2 and compare.",
      table(["Item", "Our estimate"], first=["Fixed prefix tokens (system + tools + task)", "Tokens added per step", "Steps per task (typical / tail)",
            "Total input = nP + s·n(n−1)/2", "Cache hit ratio assumed", "Cost per task", "Success rate (measured or assumed)", "Cost to fix one failure", "Loaded cost per success", "Tasks per minute at peak"])
      + table(["Change", "Predicted saving", "Observed", "Risk to quality"], 3)),
 page(4, "What can go wrong", "45 minutes", "Mark every place outside text enters. For each, assume the model obeys it.",
      "<div class='draw'>Draw the data flow here</div>"
      + table(["Entry point", "Worst action if obeyed", "Credential used", "ASI id", "Prevent / approve / limit / detect / accept"], 6)),
 page(5, "Safe defaults", "75 minutes", "Run Labs 3 and 4. Add one control. Then write input that gets past it.",
      table(["Bad input or failure", "Before", "After our control", "Cost to honest users"], 5)
      + lines("Our control, in code or pseudocode:", 4) + lines("What still gets through, and what would address it:", 4)),
 page(6, "Operate it", "45 minutes", "It is 2 a.m. and the agent's actions have tripled.",
      table(["Service level", "Objective", "Alert", "Who is woken"], 4)
      + table(["Detection", "Signal in the trace", "Expected false positives"], 3)
      + table(["Containment step", "Command or switch", "Time to effect", "Owner"], first=["Stop all writes", "Disable one tool", "Revoke agent credentials", "Freeze memory writes", "Find affected tasks"])),
 page(7, "Go-live review", "45 minutes", "Present to someone who can say no. Score 0 to 3 on each line.",
      table(["Dimension", "Evidence", "Score 0-3"], first=["Value", "Authority", "Cost", "Evidence (evals, gate tests)", "Response (kill switch, playbook)"])
      + "<p class='q'>Verdict (circle one)</p><p class='v'>SHIP &nbsp;&nbsp;·&nbsp;&nbsp; SHIP WITH LIMITS &nbsp;&nbsp;·&nbsp;&nbsp; STOP</p>"
      + table(["Residual risk", "Named owner", "Review date"], 4) + lines("What we will do on Monday:", 3)),
]
css = """@page{size:A4;margin:15mm 15mm 14mm;@bottom-center{content:"Agentic AI, End to End · workshop workbook · " counter(page);font:7.5pt Poppins;color:#8b93a1}}
body{font-family:Lora;font-size:9.5pt;color:#1c2433}section{break-after:page}section:last-child{break-after:auto}
.ey{font:600 8pt Poppins;letter-spacing:.14em;text-transform:uppercase;color:#1f8f8a}
h1{font:700 18pt Poppins;color:#10213f;margin:2pt 0 8pt;padding-bottom:6pt;border-bottom:2.2pt solid #1f8f8a}
.g{font-style:italic;color:#4a5263}.q{font:600 9pt Poppins;margin:10pt 0 2pt;color:#10213f}.l{border-bottom:.7pt solid #aab3c5;height:7.5mm}
table{width:100%;border-collapse:collapse;margin:8pt 0;table-layout:fixed}th{background:#14264a;color:#fff;font:600 7.6pt Poppins;text-align:left;padding:4pt 5pt}
td{border:.6pt solid #c9d1e0;height:9.5mm;font:7.8pt Poppins;padding:2pt 5pt;vertical-align:middle}
.draw{height:75mm;border:1pt dashed #8b93a1;border-radius:6pt;color:#8b93a1;font:8pt Poppins;padding:5pt}
.v{font:700 14pt Poppins;text-align:center;color:#10213f}"""
doc = weasyprint.HTML(string="<html><head><meta charset='utf-8'><title>Agentic AI, End to End: workshop workbook</title></head><body>" + "".join(pages) + "</body></html>").render(stylesheets=[weasyprint.CSS(string=css)])
doc.write_pdf("Agentic-AI-End-to-End-workshop-workbook.pdf"); print(len(doc.pages), "pages")
