"""Generate the editable English presentation delivered with the assignment."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
NAVY, INK, BLUE, LIGHT, WHITE = '203864','172B4D','176B87','EFF4FA','FFFFFF'
slides = [
('GENIE VINA', 'Service Operations Metrics API', [
    'Connext GNOM · Estimator / Studio',
    'REST API · PostgreSQL · JWT · Automated Testing',
    'Team G04 — KITS 2026'],
    'Registration, payment, and refund data is scattered across administration tools. This project centralizes operational records and defines consistent business metrics.'),
('01 / THE CHALLENGE', 'From scattered data to consistent metrics', [
    'Manage customers, orders, and individual AI usage events.',
    'Track status changes: who changed what, when, and why.',
    'Report paying customers, registrations, revenue, and refunds.',
    'Deliver 16 HTTP operations, Swagger, tests, docs, and slides.'],
    'The scope is operational record management. QUOTE represents one software estimate; WEBSITE represents one generated website. Integrating an AI model or payment gateway is outside the assignment scope.'),
('02 / ARCHITECTURE', 'One request, one transaction', [
    'Client / Swagger → FastAPI → JWT validation → permissions.',
    'Pydantic validates requests; SQL values are parameterized.',
    'PostgreSQL enforces uniqueness, foreign keys, dates, and states.',
    'Commit before responding; roll back the entire operation on error.'],
    'The database dependency uses scope=function so the transaction finishes before a successful response is sent. Both the API and the database enforce business rules, including during concurrent writes.'),
('03 / DATA MODEL', 'ERD: five business entities', [],
    'Each child record belongs to one parent, with one-to-many relationships. customer_code is unique; member email is unique regardless of case. Foreign keys use RESTRICT to preserve related records. The additional technical table revoked_tokens has token_hash as its primary key and expires_at; it is separate from the five business entities.'),
('04 / DESIGN DECISIONS', 'Designing for correctness', [
    'NUMERIC(18,2) and Decimal preserve monetary precision.',
    'TIMESTAMPTZ; reporting days use Asia/Ho_Chi_Minh.',
    'FK RESTRICT blocks deleting customers with orders or AI events.',
    'created_at ensures events do not precede customer registration.',
    'PBKDF2 password hashes; SHA-256 hashes for revoked JWTs.'],
    'Refunds cover the full order amount. The system preserves paid_at and sets refunded_at. Neither plaintext passwords nor raw revoked tokens are stored. Monetary values are returned as decimal strings to preserve precision.'),
('05 / REST API', '16 operations, one response contract', [
    'Authentication: login / logout — 2 operations.',
    'Customers: create, list, detail, update, delete — 5.',
    'Orders, status updates, and status history — 5.',
    'AI results: record / query — 2.',
    'Metrics: summary / daily — 2.'],
    'Swagger documents request and response models, Bearer authentication, and errors. Every response contains status, message, and data. OpenAPI is generated from the running application models to keep the contract consistent with the code.'),
('06 / ACCESS CONTROL', 'Check current permissions on every request', [
    'ADMIN: all operations, including customer deletion.',
    'OPERATOR: create and update records; change order status.',
    'VIEWER: read records and view metrics only.',
    'HS256 JWTs expire after 30 minutes; logout revokes the token.',
    'Client-supplied role claims do not grant permissions.'],
    'Demonstrate a VIEWER write request returning 403. Log out and reuse the same token to receive 401. Roles are loaded from the database on every request, so role changes take effect without waiting for token expiry. Revocation persists across application restarts.'),
('07 / ORDER LIFECYCLE', 'Controlled transitions with an audit trail', [
    'PENDING → PAID or FAILED; PAID → REFUNDED.',
    'Reject reverse transitions and all unsupported state changes.',
    'A reason is required; the actor is identified through the JWT.',
    'FOR UPDATE row locks serialize concurrent payment requests.',
    'A trigger records history within the order update transaction.'],
    'If two requests attempt to pay the same order, one succeeds and the other is rejected after observing the updated PAID status. Only one history entry is created. If the history trigger fails, the order status update is rolled back as well.'),
('08 / METRICS 1–2', 'Count customers and compare equal periods', [
    'Paying customers: distinct customers with PAID orders in range.',
    'First-time: earliest paidAt across all currently PAID orders.',
    'Returning customers = paying customers − first-time customers.',
    'New registrations: signedUpAt within the reporting period.',
    'Growth uses an equal-length prior period; prior = 0 → null.'],
    'Count each paying customer once even if they place several orders. A customer whose first valid payment falls in the reporting period remains first-time even if they pay twice in that period. The first payment must be determined using all prior history, not just the requested period.'),
('09 / METRICS 3–4', 'Revenue, refunds, and days without sales', [
    'Revenue: SUM(amount) for currently PAID orders, by paidAt.',
    'Average daily revenue = revenue / all days in the period.',
    'Refunds: total amount and order count, by refundedAt.',
    'Daily revenue includes every date; days without sales return 0.',
    'Range: [from 00:00, day after to 00:00), UTC+07.'],
    'Do not subtract refunds from the defined revenue metric. Because a valid order must currently be PAID, refunding an order can change the report for its original payment period. This follows the assignment definition. Both from and to are included as local calendar days.'),
('10 / VERIFICATION', 'Test the cases that are easy to miscount', [
    'Unit tests: distinct counts, repeat buyers, growth, and decimals.',
    'UTC+07 boundaries, empty days, and refunds outside the period.',
    'HTTP tests on PostgreSQL: CRUD, roles, JWTs, and logout.',
    'Concurrent status updates and automatic history recording.',
    'Reproducible seed: 60 customers, 30 days, synthetic identities.'],
    'Run the README commands for the latest test count. Integration tests use randomly named schemas and clean them up afterwards, without modifying business tables in the default schema. Without TEST_DATABASE_URL, HTTP tests are skipped and must not be reported as verified.'),
('11 / LIVE DEMO', 'Connect operational events to the reports', [
    'Log in as ADMIN → create a customer → create a PENDING order.',
    'Mark it PAID → inspect history → view summary and daily metrics.',
    'Mark it REFUNDED → compare revenue and refund figures.',
    'Log in as VIEWER → attempt a write and receive 403.',
    'Log out → reuse the token and receive 401.'],
    'Use from=2026-10-26 and to=2026-11-24 for the default seed dataset. Use the current date in Vietnam for newly created demo payments. The server records the real payment timestamp, so new payments do not appear in the old seed period.'),
('12 / HANDOVER', 'Code, evidence, and team review', [
    'A: ERD / seed / customers; B: orders / AI; C: metrics / tests.',
    'D: authentication / Swagger; E: Git / docs / presentation.',
    'Use feature branches and PRs with clear validation steps.',
    'Require independent review before merging into main.',
    'Deliver GitHub, OpenAPI, a demo guide, and editable slides.'],
    'The team must enter real member names, complete an independent review, and submit the required links. Do not invent contribution history or reviewers. Possible extensions include SQL aggregation for larger datasets, login rate limiting, and production operations if the scope expands.'),
]



# Native PowerPoint shapes, tables, connectors, and charts remain editable.
from datetime import date
import sys

from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_TICK_MARK
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement

sys.path.insert(0, str(ROOT))
from scripts.generate_seed import build_dataset
from app.metrics import Window, calculate_summary, calculate_daily

BG, NAVY, INK, BLUE = 'F4F7FB', '172E50', '223B53', '087F8C'
WHITE, MUTED, LINE, ORANGE, GREEN, RED = 'FFFFFF', '61748B', 'D8E2EE', 'E99936', '167A64', 'B94853'
PALE_BLUE, PALE_GREEN, PALE_ORANGE = 'E3F1F4', 'E5F3ED', 'FFF0DD'
FONT = 'Arial'


def text(slide, x, y, w, h, value, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(str(value).split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name, p.font.size, p.font.bold = FONT, Pt(size), bold
        p.font.color.rgb = RGBColor.from_string(color)
        p.alignment = align
        p.space_before = p.space_after = Pt(0)
        p.line_spacing = 1.12
    return shape


def shape(slide, x, y, w, h, fill=WHITE, border=None, rounded=True):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    item = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        item.adjustments[0] = .12
    item.fill.solid()
    item.fill.fore_color.rgb = RGBColor.from_string(fill)
    if border:
        item.line.color.rgb = RGBColor.from_string(border)
        item.line.width = Pt(1)
    else:
        item.line.fill.background()
    return item


def connector(slide, x1, y1, x2, y2, color=BLUE, arrow=True, width=2):
    item = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    item.line.color.rgb = RGBColor.from_string(color)
    item.line.width = Pt(width)
    if arrow:
        end = OxmlElement('a:tailEnd')
        end.set('type', 'triangle')
        item.line._get_or_add_ln().append(end)
    return item


def pill(slide, x, y, w, value, fill=PALE_BLUE, color=BLUE):
    shape(slide, x, y, w, .34, fill)
    text(slide, x+.07, y+.065, w-.14, .22, value, 10, color, True, PP_ALIGN.CENTER)


def card(slide, x, y, w, h, title, body='', accent=BLUE, fill=WHITE, title_size=19, body_size=15):
    shape(slide, x, y, w, h, fill)
    shape(slide, x, y, .045, h, accent, rounded=False)
    text(slide, x+.22, y+.18, w-.44, .38, title, title_size, accent, True)
    if body:
        text(slide, x+.22, y+.73, w-.44, h-.84, body, body_size, INK)


def stat(slide, x, y, w, value, label, color=BLUE, fill=WHITE):
    shape(slide, x, y, w, 1.12, fill)
    text(slide, x+.18, y+.14, w-.36, .48, value, 29, color, True)
    text(slide, x+.18, y+.73, w-.36, .23, label, 11, MUTED)


def base(prs, index, label, title, subtitle=''):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(BG)
    shape(slide, .55, .45, .11, .25, BLUE, rounded=False)
    text(slide, .82, .46, 11.8, .25, label, 11, BLUE, True)
    text(slide, .62, 1.02, 12.1, .68, title, 29, NAVY, True)
    if subtitle:
        text(slide, .65, 1.77, 12, .35, subtitle, 13, MUTED)
    shape(slide, .65, 6.98, 12.03, .012, LINE, rounded=False)
    text(slide, .65, 7.12, 11.4, .18, 'G04  /  GENIE VINA  /  CONNEXT GNOM', 9, MUTED)
    text(slide, 12.18, 7.08, .5, .24, f'{index+1:02}', 11, BLUE, True, PP_ALIGN.RIGHT)
    return slide


def table(slide, x, y, widths, rows, font_size=15):
    heights = [.52] + [.60] * (len(rows)-1)
    tbl = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights))).table
    for j, width in enumerate(widths):
        tbl.columns[j].width = Inches(width)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(heights[i])
        for j, value in enumerate(row):
            cell = tbl.cell(i,j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(NAVY if i == 0 else WHITE if i % 2 else 'EAF0F7')
            cell.margin_left = Inches(.13)
            cell.margin_right = Inches(.10)
            cell.margin_top = cell.margin_bottom = Inches(.07)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.font.name, p.font.size = FONT, Pt(font_size if i else font_size-1)
            p.font.bold = i == 0 or j == 0
            p.font.color.rgb = RGBColor.from_string(WHITE if i == 0 else INK)
    return tbl


def entity(slide, x, y, w, title, fields, key_color=BLUE):
    row_h = .27
    h = .5 + .18 + len(fields)*row_h
    shape(slide, x,y,w,h,WHITE,LINE)
    shape(slide,x,y,w,.5,NAVY,rounded=False)
    text(slide,x+.12,y+.12,w-.24,.25,title,15,WHITE,True)
    for i,field in enumerate(fields):
        color=key_color if 'PK' in field or 'FK' in field or 'UK' in field else INK
        text(slide,x+.14,y+.64+i*row_h,w-.28,.23,field,12.5,color,'PK' in field)
    return h


def cover(prs, metrics):
    slide=prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb=RGBColor.from_string(NAVY)
    text(slide,.7,.64,6,.3,'GENIE VINA  /  TEAM G04',12,'74D6DA',True)
    text(slide,.7,1.5,6.1,1.95,'Service Operations\nMetrics API',37,WHITE,True)
    text(slide,.75,3.75,5.6,.85,'From customer events\nto consistent business metrics.',21,'D2DFEF')
    pill(slide,.75,5.23,1.65,'FASTAPI',BLUE,WHITE)
    pill(slide,2.55,5.23,1.85,'POSTGRESQL',BLUE,WHITE)
    pill(slide,4.55,5.23,1.45,'JWT',BLUE,WHITE)
    for x,title,subtitle in [(7.35,'RECORD','Customers · Orders · AI'),(10.15,'REPORT','Summary · Daily')]:
        shape(slide,x,2.0,2.5,1.45,'244567')
        text(slide,x+.18,2.25,2.14,.3,title,18,'74D6DA',True)
        text(slide,x+.18,2.89,2.15,.32,subtitle,11,WHITE)
    connector(slide,9.86,2.72,10.12,2.72,'74D6DA')
    for x,v,l in [(7.35,'16','HTTP operations'),(10.15,'4','business metrics')]:
        text(slide,x,4.15,2.45,.76,v,46,WHITE,True)
        text(slide,x,5.03,2.45,.35,l,14,'D2DFEF')
    text(slide,.75,7.06,11,.2,'CONNEXT GNOM  /  ESTIMATOR + STUDIO  /  KITS 2026',10,'D2DFEF')
    return slide


def challenge(prs,m):
    s=base(prs,1,'01 / THE CHALLENGE','One service. Scattered operational data.','Centralize records before calculating business metrics.')
    for i,(a,b) in enumerate([('Registration tools','New customers'),('Payment tools','Paid and refunded orders'),('AI activity logs','Quotes and websites')]):
        card(s,.65,2.4+i*1.19,3.0,1.1,a,b,title_size=16,body_size=12)
        connector(s,3.75,2.91+i*1.19,4.6,4.03)
    card(s,4.65,3.13,3.65,1.8,'OPERATIONS API','One data model\nOne response contract',title_size=20,body_size=18)
    connector(s,8.43,4.03,9.15,4.03)
    card(s,9.3,2.4,3.35,1.1,'Manage','Customers, orders, AI events',title_size=18,body_size=12)
    card(s,9.3,3.73,3.35,1.1,'Audit','Who changed what, and why',accent=GREEN,title_size=18,body_size=12)
    card(s,9.3,5.06,3.35,1.1,'Measure','Customers, revenue, refunds',accent=ORANGE,title_size=18,body_size=12)
    text(s,.7,6.49,12,.25,'Scope: manage business records; AI generation and payment gateways are outside this assignment.',12,MUTED)
    return s


def architecture(prs,m):
    s=base(prs,2,'02 / ARCHITECTURE','One request, one transaction','Validation happens in the API; constraints remain enforced in PostgreSQL.')
    data=[('01','Client','Swagger / HTTP'),('02','Identity','JWT + current role'),('03','FastAPI','Pydantic validation'),('04','SQL','Parameterized values'),('05','PostgreSQL','FKs + triggers')]
    for i,(n,t,b) in enumerate(data):
        x=.65+i*2.47
        card(s,x,2.7,2.15,1.7,t,b,title_size=18,body_size=12)
        pill(s,x,2.24,.5,n)
        if i<4:connector(s,x+2.19,3.55,x+2.43,3.55)
    shape(s,.65,4.87,12.03,1.37,NAVY)
    text(s,.9,5.08,3.1,.3,'TRANSACTION BOUNDARY',14,'74D6DA',True)
    text(s,.9,5.62,4.1,.27,'Order update + automatic history',15,WHITE)
    pill(s,6.02,5.22,2.45,'SUCCESS → COMMIT',GREEN,WHITE)
    pill(s,9.03,5.22,2.95,'ERROR → ROLLBACK',RED,WHITE)
    text(s,.7,6.55,12,.23,'Commit completes before the response is sent.',12,MUTED)
    return s


def erd(prs,m):
    s=base(prs,3,'03 / DATA MODEL','Five business entities, explicit relationships','PK = primary key   ·   FK = foreign key   ·   UK = unique key   ·   1:N = one-to-many')
    # Draw relationships first so cards cover endpoints without covering labels.
    connector(s,3.73,3.1,4.53,3.1,arrow=False)
    connector(s,1.95,4.35,1.95,5.08,arrow=False)
    connector(s,8.15,3.1,9.05,3.1,arrow=False)
    connector(s,10.9,4.35,10.9,5.08,arrow=False)
    entity(s,.65,2.32,3.05,'customers',['id  PK','customer_code  UK','name · country','signup_method','signed_up_at'])
    entity(s,4.55,2.32,3.55,'orders',['id  PK','customer_id  FK → customers','package_name · amount','status · created_at','paid_at · refunded_at'])
    entity(s,9.07,2.32,3.6,'order_status_histories',['id  PK','order_id  FK → orders','changed_by  FK → members','previous_status · new_status','reason · changed_at'])
    entity(s,.65,5.08,3.05,'ai_results',['id  PK','customer_id  FK → customers','type · created_at'])
    entity(s,9.07,5.08,3.6,'members',['id  PK · email  UK','name · password_hash','role · created_at'])
    text(s,3.77,2.76,.72,.25,'1 : N',12,BLUE,True,PP_ALIGN.CENTER)
    text(s,8.2,2.76,.8,.25,'1 : N',12,BLUE,True,PP_ALIGN.CENTER)
    text(s,2.1,4.64,1,.23,'1 : N',12,BLUE,True)
    text(s,11.1,4.64,1,.23,'N : 1',12,BLUE,True)
    card(s,4.55,5.10,3.55,1.38,'Technical table','revoked_tokens\ntoken_hash PK · expires_at',accent=ORANGE,title_size=16,body_size=12)
    return s


def decisions(prs,m):
    s=base(prs,4,'04 / DESIGN DECISIONS','Make the rules visible in the data model')
    for x,y,title,body,accent in [
        (.65,2.18,'01  MONEY','NUMERIC(18,2) + Decimal\nPreserve monetary values',BLUE),
        (6.8,2.18,'02  TIME','TIMESTAMPTZ + UTC+07 reports\nUse explicit calendar-day boundaries',GREEN),
        (.65,3.98,'03  RELATIONSHIPS','FK RESTRICT + unique customer codes\nProtect related records',ORANGE),
        (6.8,3.98,'04  IDENTITY','PBKDF2 passwords + JWT revocation\nRead current roles from the database',BLUE)]:
        card(s,x,y,5.87,1.51,title,body,accent=accent,title_size=18,body_size=15)
    shape(s,.65,5.9,12.03,.67,PALE_BLUE)
    text(s,.9,6.1,11.5,.30,'TIME RULE     Registration  ≤  Order created  ≤  Paid  ≤  Refunded',17,BLUE,True)
    return s


def apis(prs,m):
    s=base(prs,5,'05 / REST API','16 operations, one response contract','Interactive documentation is available at /docs; the contract is generated from runtime models.')
    table(s,.65,2.28,[2.3,3.35,.85],[['Group','Main route','Count'],['Authentication','/api/auth/*','2'],['Customers','/api/customers','5'],['Orders','/api/orders','3'],['Status / history','/api/orders/{id}/*','2'],['AI results','/api/ai-results','2'],['Metrics','/api/metrics/*','2']],14)
    shape(s,7.67,2.28,5.0,2.9,NAVY)
    text(s,7.95,2.55,4.4,.28,'CONSISTENT RESPONSE',12,'74D6DA',True)
    text(s,7.95,3.12,4.4,1.7,'{\n  "status": 200,\n  "message": "success",\n  "data": { ... }\n}',20,WHITE)
    pill(s,7.68,5.56,2.2,'SWAGGER',PALE_BLUE,BLUE)
    pill(s,10.05,5.56,2.62,'OPENAPI 3.1',PALE_BLUE,BLUE)
    return s


def access(prs,m):
    s=base(prs,6,'06 / ACCESS CONTROL','Permissions come from the current database role','JWT identifies the member; it does not grant client-defined permissions.')
    table(s,.65,2.28,[2.18,1.65,1.65,1.65,2.15,2.75],[
        ['Role','Read','Metrics','Write','Change status','Delete customer'],
        ['ADMIN','YES','YES','YES','YES','YES'],
        ['OPERATOR','YES','YES','YES','YES','—'],
        ['VIEWER','YES','YES','—','—','—']],13)
    steps=[('LOGIN','Verify password'),('JWT','HS256 · 30 minutes'),('REQUEST','Check role + revocation'),('LOGOUT','Persist token hash')]
    for i,(title,body) in enumerate(steps):
        x=.65+i*3.07
        card(s,x,5.0,2.83,1.18,title,body,title_size=16,body_size=12)
        if i<3:connector(s,x+2.86,5.6,x+3.04,5.6)
    text(s,.7,6.52,12,.25,'403 = insufficient permissions     ·     401 = missing, invalid, expired, or revoked token',13,MUTED)
    return s


def states(prs,m):
    s=base(prs,7,'07 / ORDER LIFECYCLE','Only three transitions are allowed','New orders start as PENDING. Every successful transition produces an audit record.')
    for x,y,w,label,color in [(.85,2.8,2.5,'PENDING',ORANGE),(5.1,2.8,2.5,'PAID',GREEN),(9.35,2.8,2.5,'REFUNDED',BLUE),(5.1,4.48,2.5,'FAILED',RED)]:
        shape(s,x,y,w,.83,color)
        text(s,x,y+.26,w,.32,label,21,WHITE,True,PP_ALIGN.CENTER)
    connector(s,3.42,3.21,5.02,3.21,GREEN)
    connector(s,7.68,3.21,9.27,3.21,BLUE)
    connector(s,2.1,3.68,5.02,4.89,RED)
    text(s,3.54,2.74,1.35,.25,'payment',12,GREEN,align=PP_ALIGN.CENTER)
    text(s,7.8,2.74,1.35,.25,'full refund',12,BLUE,align=PP_ALIGN.CENTER)
    shape(s,.65,5.7,12.03,.8,NAVY)
    text(s,.9,5.89,11.5,.37,'AUDIT RECORD   old status  +  new status  +  member  +  reason  +  timestamp',17,WHITE)
    text(s,8.8,4.48,3.4,.7,'FOR UPDATE serializes\nconcurrent status changes.',15,MUTED)
    return s


def customers(prs,m):
    s=base(prs,8,'08 / METRICS 1–2','Count people once. Compare equal periods.','Default synthetic seed · 26 Oct–24 Nov 2026 · 30 calendar days · UTC+07')
    stat(s,.65,2.25,3.6,str(m['payingCustomers']),'PAYING CUSTOMERS')
    stat(s,4.48,2.25,3.6,str(m['firstTimeCustomers']),'FIRST-TIME CUSTOMERS',GREEN)
    stat(s,8.31,2.25,4.36,str(m['returningCustomers']),'RETURNING CUSTOMERS',ORANGE)
    text(s,.8,3.66,5.6,.35,'31 distinct customers = 30 first-time + 1 returning',16,NAVY,True)
    for i,(label,before,current,note) in enumerate([
        ('CUSTOMER A',True,True,'Payment before period → returning'),
        ('CUSTOMER B',False,True,'First valid payment in period → first-time')]):
        y=4.32+i*.83
        text(s,.8,y,1.65,.24,label,11,MUTED,True)
        connector(s,2.5,y+.12,6.25,y+.12,LINE,False)
        shape(s,4.03,y-.11,2.23,.46,PALE_BLUE)
        if before:shape(s,3.0,y+.015,.13,.20,ORANGE)
        shape(s,4.7,y+.015,.13,.20,GREEN)
        text(s,.8,y+.32,5.8,.25,note,12,MUTED)
    text(s,2.62,6.12,1.2,.22,'Before',11,MUTED)
    text(s,4.2,6.12,1.9,.22,'Reporting period',11,BLUE)
    card(s,7.08,3.8,5.59,2.62,'NEW REGISTRATIONS',
        '34 previous  →  26 current\nGrowth = (26 − 34) / 34 × 100\n−23.53%   ·   prior = 0 → null',accent=ORANGE,title_size=18,body_size=19)
    text(s,.8,6.58,12,.23,'First-time classification uses the earliest payment across all currently PAID orders.',12,MUTED)
    return s


def revenue(prs,m,daily):
    s=base(prs,9,'09 / METRICS 3–4','Revenue, refunds, and the quiet days','Default synthetic seed · 26 Oct–24 Nov 2026 · VND · refunds reported separately')
    stat(s,.65,2.25,3.7,'11,354,000','REVENUE · CURRENTLY PAID')
    stat(s,4.58,2.25,3.7,'378,466.67','AVERAGE PER CALENDAR DAY',GREEN)
    stat(s,8.51,2.25,4.16,'3,087,000','REFUNDED · 13 ORDERS',ORANGE)
    data=CategoryChartData()
    data.categories=[item['date'].strftime('%d %b') for item in daily['items']]
    data.add_series('Daily revenue (VND)',[float(item['revenue']) for item in daily['items']])
    chart=s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.8),Inches(3.68), Inches(11.8), Inches(2.65),data).chart
    chart.has_legend=False; chart.has_title=False
    chart.chart_style=10
    series=chart.series[0]
    series.format.fill.solid();series.format.fill.fore_color.rgb=RGBColor.from_string(BLUE)
    series.format.line.fill.background()
    chart.category_axis.tick_labels.font.size=Pt(9)
    chart.category_axis.tick_labels.font.name=FONT
    chart.category_axis.tick_label_spacing=5
    chart.category_axis.major_tick_mark=XL_TICK_MARK.NONE
    chart.value_axis.tick_labels.font.size=Pt(9)
    chart.value_axis.tick_labels.number_format='#,##0'
    chart.value_axis.minimum_scale=0
    chart.value_axis.has_major_gridlines=True
    chart.value_axis.major_gridlines.format.line.color.rgb=RGBColor.from_string(LINE)
    text(s,.8,6.5,12,.3,'All 30 dates are included. 24 Nov has zero revenue. Revenue / 30 = daily average.',13,BLUE,True)
    return s


def verification(prs,m):
    s=base(prs,10,'10 / VERIFICATION','Test the rules, then test the full request','Evidence snapshot: 146 existing tests passed in the PostgreSQL verification run.')
    card(s,.65,2.35,3.7,2.55,'UNIT TESTS','Distinct customers\nPrevious periods + growth\nRefunds + day boundaries\nDecimal calculations',title_size=20,body_size=16)
    card(s,4.81,2.35,3.7,2.55,'HTTP + DATABASE','CRUD + constraints\nRole-based permissions\nJWT login + revocation\nConcurrent transitions',accent=GREEN,title_size=20,body_size=16)
    card(s,8.97,2.35,3.7,2.55,'ARTIFACT CHECKS','OpenAPI validation\nRuntime / contract match\nPresentation structure\nReproducible seed data',accent=ORANGE,title_size=20,body_size=16)
    shape(s,.65,5.25,12.03,1.1,NAVY)
    text(s,.9,5.48,11.5,.52,'60 synthetic customers   /   30 days   /   isolated PostgreSQL schemas',22,WHITE,True)
    text(s,.8,6.53,12,.23,'Known review finding: large-amount order-list precision needs a fix and a regression test.',12,RED)
    return s


def demo(prs,m):
    s=base(prs,11,'11 / LIVE DEMO','Follow one order from payment to report','Use the current Vietnam date for live payments; the server records the real payment timestamp.')
    for i,(title,body,color) in enumerate([
        ('01  LOG IN','ADMIN token',BLUE),('02  CREATE','Customer + PENDING order',ORANGE),
        ('03  PAY','PAID + automatic history',GREEN),('04  REPORT','Summary + daily revenue',BLUE)]):
        x=.65+i*3.07
        card(s,x,2.67,2.83,1.55,title,body,accent=color,title_size=17,body_size=13)
        if i<3:connector(s,x+2.87,3.43,x+3.04,3.43)
    card(s,.65,4.78,3.7,1.25,'REFUND → REPORT','Compare revenue and refunds',accent=ORANGE,title_size=17,body_size=13)
    card(s,4.81,4.78,3.7,1.25,'VIEWER WRITE → 403','Permission denied',accent=RED,title_size=17,body_size=13)
    card(s,8.97,4.78,3.7,1.25,'REUSE TOKEN → 401','Log out before retrying',accent=RED,title_size=17,body_size=13)
    text(s,.8,6.5,12,.25,'Say what should happen first. Then show the response and explain why it happened.',13,MUTED)
    return s


def handover(prs,m):
    s=base(prs,12,'12 / HANDOVER','A reviewable delivery, with clear ownership','Source code · ERD · OpenAPI · synthetic data · automated tests · demo guide · editable slides')
    for i,(letter,title,body) in enumerate([
        ('A','DATA','ERD · seed\nCustomers'),('B','OPERATIONS','Orders · AI\nStatus history'),('C','METRICS','Summary · daily\nCalculation tests'),('D','PLATFORM','JWT · roles\nSwagger · errors'),('E','DELIVERY','Git · docs\nPresentation')]):
        x=.65+i*2.46
        pill(s,x,2.45,.5,letter)
        card(s,x,3.0,2.15,1.75,title,body,title_size=15,body_size=14)
    shape(s,.65,5.2,12.03,.85,NAVY)
    text(s,.9,5.45,11.5,.35,'Feature branch  →  validation  →  pull request  →  independent review  →  merge',18,WHITE,True)
    text(s,.8,6.46,12,.25,'Repository: github.com/huynhat2004/G04-GenieVina-KITS   ·   Pull request #5',13,BLUE)
    return s


def main():
    dataset=build_dataset()
    window=Window(date(2026,10,26),date(2026,11,24))
    metrics=calculate_summary(dataset['customers'],dataset['orders'],window)
    daily=calculate_daily(dataset['orders'],window)
    prs=Presentation()
    prs.core_properties.language='en-US'
    prs.core_properties.title='Genie Vina | Service Operations Metrics API'
    prs.core_properties.subject='Visual architecture, data model, business rules, and operational metrics'
    prs.slide_width,prs.slide_height=Inches(13.333),Inches(7.5)
    renderers=[cover,challenge,architecture,erd,decisions,apis,access,states,customers,
               lambda p,m:revenue(p,m,daily),verification,demo,handover]
    for i,renderer in enumerate(renderers):
        slide=renderer(prs,metrics)
        slide.notes_slide.notes_text_frame.text=slides[i][3]
    prs.slides[8].notes_slide.notes_text_frame.text += '\nVisible figures are generated from the default synthetic seed for 26 October–24 November 2026. Payment markers are explanatory examples, not a complete customer event history.'
    prs.slides[9].notes_slide.notes_text_frame.text += '\nThe editable column chart contains all 30 seed dates, including zero-revenue dates. Monetary totals are computed with Decimal; chart plotting uses numeric values for display.'
    prs.slides[10].notes_slide.notes_text_frame.text += '\nThe 146-test result refers to the existing test suite. A subsequent audit reproduced precision loss for a very large amount in the order list endpoint. The fix and a regression test remain pending; do not describe this snapshot as proof that no defects remain.'
    dest=ROOT/'docs/Genie-Vina.pptx'
    prs.save(dest)
    reopened=Presentation(dest)
    assert len(reopened.slides)==13
    for i,slide in enumerate(reopened.slides,1):
        assert slide.notes_slide.notes_text_frame.text.strip()
        for item in slide.shapes:
            assert item.left>=0 and item.top>=0,(i,item.name)
            assert item.left+item.width<=prs.slide_width+20,(i,item.name,'right edge')
            assert item.top+item.height<=prs.slide_height+20,(i,item.name,'bottom edge')
    chart=reopened.slides[9].shapes
    charts=[item.chart for item in chart if item.has_chart]
    assert len(charts)==1 and len(charts[0].series[0].values)==30
    assert sum(charts[0].series[0].values)==float(metrics['revenue'])
    print(f'Generated {len(reopened.slides)} visual slides; editable chart and seed totals validated.')


if __name__=='__main__':
    main()
