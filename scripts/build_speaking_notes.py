"""Build Vietnamese speaker notes matching the 13-slide English presentation."""
from pathlib import Path
from datetime import date
import json
import sys

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.generate_seed import build_dataset
from app.metrics import Window, calculate_summary

SCRIPT = [
('Service Operations Metrics API', 'Giới thiệu dự án', '25 giây',
 'Chỉ vào Record → Report để giới thiệu hai nhiệm vụ: ghi nhận nghiệp vụ và tạo báo cáo.',
 ['Em chào thầy/cô và các bạn. Nhóm em là nhóm 04. Hôm nay nhóm em trình bày dự án xây dựng API chỉ số vận hành cho dịch vụ Connext GNOM của Genie Vina.',
  'Mục tiêu của nhóm là quản lý tập trung dữ liệu khách hàng, đơn hàng và hoạt động sử dụng AI, sau đó tính toán các chỉ số theo một định nghĩa thống nhất.'],
 'Trước tiên, em xin trình bày vấn đề mà hệ thống cần giải quyết.'),
('One service. Scattered operational data.', 'Bài toán và phạm vi', '35 giây',
 'Đi từ ba nguồn dữ liệu bên trái, qua Operations API, đến Manage / Audit / Measure bên phải.',
 ['Connext GNOM có hai dịch vụ chính: Estimator tạo báo giá phần mềm và Studio tạo website bằng AI. Khách hàng thanh toán theo gói dịch vụ.',
  'Dữ liệu đăng ký, thanh toán và sử dụng AI nằm ở các công cụ khác nhau, nên việc tổng hợp báo cáo khó nhất quán. Hệ thống của nhóm tập trung dữ liệu để quản lý, truy vết thay đổi và thống kê.',
  'Trong phạm vi đề, nhóm quản lý các bản ghi nghiệp vụ; chưa tích hợp cổng thanh toán hay mô hình AI thực tế.'],
 'Để thực hiện những nhiệm vụ này, nhóm tổ chức hệ thống theo luồng sau.'),
('One request, one transaction', 'Kiến trúc và transaction', '40 giây',
 'Chỉ vào từng bước của request, rồi dừng ở Commit / Rollback.',
 ['Nhóm sử dụng FastAPI cho REST API và PostgreSQL cho lưu trữ. Một request được kiểm tra danh tính bằng JWT, kiểm tra quyền và dữ liệu đầu vào trước khi thao tác với database.',
  'Các câu SQL truyền giá trị dưới dạng tham số. Database tiếp tục bảo vệ dữ liệu bằng khóa ngoại, ràng buộc và trigger.',
  'Điểm quan trọng là transaction: cập nhật trạng thái đơn và ghi lịch sử phải cùng thành công. Nếu ghi lịch sử thất bại, trạng thái đơn cũng được rollback; hệ thống chỉ trả thành công sau khi commit hoàn tất.'],
 'Tiếp theo là mô hình dữ liệu hỗ trợ luồng nghiệp vụ này.'),
('Five business entities, explicit relationships', 'ERD và quan hệ dữ liệu', '45 giây',
 'Chỉ bốn quan hệ 1:N; nhấn mạnh changed_by tham chiếu members.',
 ['Hệ thống có năm bảng nghiệp vụ: customers, orders, ai_results, members và order_status_histories.',
  'Một khách hàng có nhiều đơn hàng và nhiều kết quả AI. Một đơn có nhiều bản ghi lịch sử. Mỗi bản ghi lịch sử xác định thành viên thực hiện thông qua changed_by.',
  'PK là khóa chính, FK là khóa ngoại và UK là giá trị duy nhất. Khóa ngoại ngăn dữ liệu tham chiếu đến đối tượng không tồn tại. Ngoài năm bảng nghiệp vụ, nhóm có bảng kỹ thuật revoked_tokens để lưu hash của token đã logout.'],
 'Từ mô hình này, nhóm đưa ra một số quyết định để bảo đảm tính đúng.'),
('Make the rules visible in the data model', 'Quyết định thiết kế', '35 giây',
 'Chỉ bốn ô Money / Time / Relationships / Identity và dòng thời gian phía dưới.',
 ['Về tiền, database dùng NUMERIC và phần tính thống kê dùng Decimal. Về thời gian, dữ liệu có múi giờ và báo cáo được tính theo ngày Việt Nam.',
  'Về quan hệ, nhóm dùng unique cho mã khách và khóa ngoại RESTRICT để bảo vệ dữ liệu liên quan. Mật khẩu được hash bằng PBKDF2, còn quyền truy cập được đọc từ database.',
  'Hệ thống cũng kiểm tra thứ tự thời gian: đăng ký không sau tạo đơn, tạo đơn không sau thanh toán, và thanh toán không sau hoàn tiền.'],
 'Những quy tắc này được cung cấp cho người dùng thông qua các nhóm API.'),
('16 operations, one response contract', 'REST API và phản hồi chung', '30 giây',
 'Chỉ bảng sáu nhóm và ví dụ JSON; không đọc hết 16 thao tác.',
 ['Nhóm triển khai 16 thao tác HTTP: xác thực có 2; khách hàng có 5; đơn hàng có 3; trạng thái và lịch sử có 2; kết quả AI có 2; thống kê có 2.',
  'Mọi phản hồi có cùng cấu trúc status, message và data. Swagger mô tả dữ liệu đầu vào, đầu ra và các lỗi. Đặc tả OpenAPI được sinh từ model của ứng dụng để hạn chế chênh lệch giữa tài liệu và code.'],
 'Không phải thành viên nào cũng được thực hiện tất cả các thao tác này.'),
('Permissions come from the current database role', 'JWT và phân quyền', '40 giây',
 'Đi theo từng hàng của bảng quyền, rồi theo luồng Login → JWT → Request → Logout.',
 ['ADMIN được quản lý toàn bộ. OPERATOR được nhập, sửa dữ liệu và đổi trạng thái đơn. VIEWER chỉ được đọc dữ liệu và xem thống kê; quyền xóa khách thuộc ADMIN.',
  'Sau đăng nhập, hệ thống cấp JWT có thời hạn 30 phút. Mỗi request kiểm tra chữ ký, thời hạn, token đã bị thu hồi chưa và vai trò hiện tại của thành viên trong database.',
  'Khi logout, hash của token được lưu trong database. Vì vậy, token chưa hết hạn vẫn bị từ chối ở những request tiếp theo và việc thu hồi tồn tại sau khi restart ứng dụng.'],
 'Sau phần quyền truy cập, em xin trình bày quy tắc quan trọng nhất của đơn hàng.'),
('Only three transitions are allowed', 'Trạng thái và audit', '40 giây',
 'Theo ba mũi tên hợp lệ; chỉ phần audit ở cuối slide.',
 ['Đơn mới bắt đầu ở PENDING. Từ đây chỉ có thể chuyển sang PAID hoặc FAILED. Đơn PAID mới được chuyển sang REFUNDED. Các chuyển đổi khác bị từ chối.',
  'Người thao tác lấy từ JWT, lý do là bắt buộc. Trigger tự ghi trạng thái cũ, trạng thái mới, người đổi, lý do và thời điểm trong cùng transaction.',
  'Khi hai request cùng xác nhận thanh toán, khóa hàng FOR UPDATE buộc chúng xử lý tuần tự. Request sau đọc trạng thái đã cập nhật nên không thể tạo thêm một lần chuyển PENDING sang PAID.'],
 'Dữ liệu nghiệp vụ này là đầu vào để tính các chỉ số vận hành.'),
('Count people once. Compare equal periods.', 'Chỉ số khách hàng và đăng ký', '50 giây',
 'Chỉ ba số 31 / 30 / 1; dùng timeline để giải thích mua lần đầu và mua lại.',
 ['Số liệu trên slide lấy từ dữ liệu giả do nhóm sinh, không phải dữ liệu kinh doanh thật. Kỳ minh họa là 26/10 đến 24/11/2026, gồm 30 ngày.',
  'Có 31 khách trả phí, gồm 30 khách lần đầu và một khách thanh toán lại. Hệ thống đếm khách không trùng. Một khách có hai đơn trong kỳ đầu vẫn chỉ thuộc nhóm lần đầu.',
  'Muốn phân loại đúng, phải tìm lần thanh toán hợp lệ đầu tiên trên toàn bộ lịch sử các đơn hiện PAID. Với đăng ký, kỳ trước có 34 khách và kỳ hiện tại có 26 khách; tỷ lệ thay đổi là âm 23,53 phần trăm. Nếu kỳ trước bằng không, hệ thống trả null.'],
 'Hai chỉ số tiếp theo liên quan đến doanh thu và hoàn tiền.'),
('Revenue, refunds, and the quiet days', 'Doanh thu, hoàn tiền và biểu đồ ngày', '45 giây',
 'Chỉ số tổng, một cột trên biểu đồ và ngày 24/11 có doanh thu 0.',
 ['Với bộ dữ liệu mẫu, doanh thu là 11.354.000 đồng; trung bình mỗi ngày khoảng 378.466,67 đồng. Hoàn tiền được thống kê riêng với 3.087.000 đồng và 13 đơn.',
  'Doanh thu chỉ tính đơn hiện PAID theo paidAt. Trung bình ngày chia cho toàn bộ 30 ngày, kể cả ngày không giao dịch. Biểu đồ luôn có đủ từng ngày, ngày không phát sinh doanh thu trả về không.',
  'Theo định nghĩa của đề, đơn REFUNDED không còn hợp lệ để tính doanh thu. Vì vậy, hoàn tiền có thể làm thay đổi báo cáo của kỳ thanh toán cũ; nhóm không tự trừ thêm khoản hoàn khỏi doanh thu.'],
 'Để kiểm chứng những quy tắc này, nhóm xây dựng các lớp kiểm thử.'),
('Test the rules, then test the full request', 'Kiểm thử và giới hạn hiện tại', '35 giây',
 'Chỉ ba nhóm kiểm tra; giải thích ngắn dòng Known review finding nếu được hỏi.',
 ['Unit test kiểm tra logic như distinct khách, kỳ trước, tăng trưởng, ranh giới ngày và hoàn tiền. Kiểm thử HTTP trên PostgreSQL kiểm tra CRUD, phân quyền, logout và cập nhật đồng thời.',
  'Trong lần kiểm chứng đã thực hiện, 146 test hiện có đều đạt. Dữ liệu mẫu có 60 khách tổng hợp và 30 ngày; test dùng schema riêng rồi tự xóa.',
  'Kết quả này không đồng nghĩa hết lỗi. Một kiểm tra bổ sung đã phát hiện mất độ chính xác với số tiền rất lớn ở API danh sách đơn. Điểm này đang cần sửa và bổ sung test hồi quy.'],
 'Sau đây nhóm sẽ minh họa các chức năng bằng một luồng demo hoàn chỉnh.'),
('Follow one order from payment to report', 'Demo Swagger', '3–4 phút',
 'Chuyển sang Swagger; dùng checklist demo ở phần 3 để thao tác.',
 ['Em sẽ đăng nhập ADMIN, tạo khách và đơn PENDING, sau đó chuyển PAID để xem lịch sử và báo cáo.',
  'Tiếp theo em chuyển REFUNDED để đối chiếu thay đổi số liệu, dùng VIEWER thử thao tác ghi để nhận 403, rồi logout và dùng lại token để nhận 401.',
  'Trước mỗi thao tác, em sẽ nêu kết quả mong đợi; sau đó chỉ ra phản hồi thực tế của hệ thống.'],
 'Sau phần demo, nhóm xin kết thúc bằng sản phẩm bàn giao và quy trình làm việc.'),
('A reviewable delivery, with clear ownership', 'Phân công và kết thúc', '25 giây',
 'Chỉ các nhóm trách nhiệm A–E và luồng branch → validation → PR → review → merge.',
 ['Nhóm phân chia công việc theo dữ liệu, nghiệp vụ, thống kê, nền tảng và bàn giao. Mã nguồn, ERD, OpenAPI, seed, test, tài liệu demo và PowerPoint được lưu cùng repository.',
  'Thay đổi được thực hiện trên nhánh riêng và đưa vào PR để thành viên khác review trước khi merge. PR bàn giao hiện là PR số 5; nhóm cần hoàn tất review độc lập.',
  'Phần trình bày của nhóm em đến đây là kết thúc. Nhóm em cảm ơn thầy/cô và các bạn đã lắng nghe, và xin nhận câu hỏi.'],
 'Dừng lại, nhìn người nghe và chờ câu hỏi. Không tự đọc tiếp toàn bộ phần hỏi–đáp dự phòng.'),
]

QA = [
('Vì sao chọn FastAPI và PostgreSQL?', 'FastAPI hỗ trợ validation và sinh OpenAPI từ model. PostgreSQL phù hợp với dữ liệu có quan hệ, cần transaction, khóa ngoại, unique, kiểu tiền chính xác và trigger. Lựa chọn này phục vụ yêu cầu của bài; nhóm chưa có benchmark để khẳng định nhanh hơn mọi công nghệ khác.'),
('Vai trò của ai_results là gì?', 'Mỗi dòng ghi nhận một kết quả sử dụng AI: QUOTE là một báo giá phần mềm, WEBSITE là một website. Một khách có nhiều kết quả. Bảng dùng để ghi nhận và tra cứu hoạt động; chưa lưu nội dung kết quả hay thực thi mô hình AI và không trực tiếp tham gia bốn chỉ số bắt buộc.'),
('Tại sao cần bảng lịch sử trạng thái?', 'Trạng thái trong orders chỉ cho biết hiện tại. Lịch sử cho biết đơn đã chuyển từ đâu sang đâu, ai thao tác, lý do và thời điểm. Tạo đơn PENDING không phải một lần chuyển trạng thái; trigger ghi khi trạng thái thực sự thay đổi.'),
('Hai request cùng xác nhận thanh toán thì sao?', 'SELECT FOR UPDATE khóa hàng. Request sau chờ request trước hoàn tất rồi đọc trạng thái mới. Một request thanh toán thành công; request còn lại thấy đơn đã PAID và bị từ chối chuyển lần nữa. Chỉ có một bản ghi lịch sử cho chuyển đổi đó.'),
('Nếu cập nhật đơn thành công nhưng ghi lịch sử thất bại?', 'Hai bước nằm trong cùng transaction; trigger ghi lịch sử lỗi thì thay đổi đơn cũng rollback. Ứng dụng hoàn tất commit trước khi gửi response thành công.'),
('Tại sao thêm created_at của orders?', 'Để xác minh đơn không được tạo trước ngày khách đăng ký và thanh toán không trước tạo đơn. Khi đã tạo, customer_id và created_at của đơn không được thay đổi.'),
('Vì sao không xóa khách đã có đơn?', 'Cần bảo toàn dữ liệu tài chính và tham chiếu. Khóa ngoại RESTRICT từ chối xóa; việc bảo vệ được thực thi ở database, không chỉ dựa vào bước kiểm tra trước ở API. Bản hiện tại cũng chặn xóa khách có kết quả AI.'),
('Một khách có ba đơn PAID trong kỳ thì tính mấy khách?', 'Một khách trả phí vì đếm distinct customer_id. Doanh thu vẫn cộng amount của cả ba đơn hợp lệ. Số khách và số đơn là hai đại lượng khác nhau.'),
('Khách mua hai lần trong kỳ đầu có được tính vào cả hai nhóm?', 'Không. Nếu lần PAID hợp lệ đầu tiên nằm trong kỳ thì khách thuộc nhóm lần đầu. Nhóm mua lại là khách có lần PAID hợp lệ đầu tiên trước kỳ. Hai nhóm không trùng nhau.'),
('Vì sao phải xem dữ liệu trước kỳ?', 'Nếu chỉ truy vấn đơn trong kỳ, khách đã từng thanh toán trước đó có thể bị nhầm là khách mới. Cần tìm MIN(paidAt) trên toàn bộ các đơn hiện PAID của khách.'),
('Kỳ trước và tỷ lệ tăng trưởng được tính thế nào?', 'D = to − from + 1 ngày. Kỳ trước là D ngày liền trước from. Tăng trưởng = (hiện tại − trước) / trước × 100. Với 26 so với 34, kết quả là −23,53%. Nếu trước = 0 thì trả null vì phép chia không xác định.'),
('Tại sao tính cả ngày doanh thu bằng không?', 'Doanh thu trung bình ngày phải phản ánh toàn bộ kỳ. Loại ngày không giao dịch sẽ làm mẫu số nhỏ đi và thổi phồng giá trị trung bình. Daily cũng phải trả đủ ngày để vẽ biểu đồ liên tục.'),
('Hoàn tiền có bị trừ thêm khỏi doanh thu không?', 'Không. Doanh thu chỉ cộng các đơn hiện PAID. Đơn REFUNDED đã bị loại khỏi tập hợp đó; khoản hoàn được thống kê riêng theo refundedAt. Không tự tạo thêm chỉ số doanh thu thuần khi đề chưa yêu cầu.'),
('Hoàn tiền hôm nay có đổi doanh thu kỳ trước không?', 'Có, theo định nghĩa hiện tại chỉ đơn đang PAID mới hợp lệ. Nếu nghiệp vụ muốn báo cáo lịch sử bất biến, cần thống nhất lại cách tính và sử dụng lịch sử trạng thái tại thời điểm báo cáo.'),
('From/to có tính ngày cuối không? Dùng giờ nào?', 'Có, bao gồm cả hai ngày theo Asia/Ho_Chi_Minh. Truy vấn dùng khoảng nửa mở từ 0 giờ ngày from đến trước 0 giờ ngày sau to. Timestamp ở múi giờ khác được quy đổi để xác định đúng ngày Việt Nam.'),
('Số liệu trên slide lấy ở đâu?', 'build_presentation.py gọi build_dataset() từ scripts/generate_seed.py, rồi calculate_summary và calculate_daily từ app/metrics.py. Dữ liệu mặc định có 60 khách, 30 ngày 26/10–24/11/2026, random seed 42 và giao dịch trước kỳ để kiểm tra mua lại. Đây là dữ liệu tổng hợp, không phải số liệu thật của doanh nghiệp. PowerPoint không đọc trực tiếp database đang chạy.'),
('JWT chưa hết hạn thì logout bằng cách nào?', 'Ứng dụng lưu SHA-256 của token và thời hạn vào revoked_tokens. Request tiếp theo kiểm tra token có bị thu hồi không. Dữ liệu này nằm trong PostgreSQL nên vẫn có hiệu lực sau restart. Logout thu hồi token hiện tại, không tự đăng xuất mọi phiên khác.'),
('Vì sao không dùng role người dùng gửi lên hoặc role trong JWT?', 'Role do client tự khai không đáng tin. Role trong token có thể cũ khi quyền đã thay đổi. Ứng dụng đọc role hiện tại từ members trên mỗi request; JWT chủ yếu xác định member thông qua sub.'),
('PBKDF2 và SHA-256 được dùng khác nhau thế nào?', 'Mật khẩu dùng PBKDF2-HMAC-SHA256 có salt và 600.000 vòng trong seed để tăng chi phí dò mật khẩu. SHA-256 của token dùng làm dấu nhận diện token bị thu hồi mà không lưu JWT thô. Không gọi hai cơ chế này là mã hóa có thể giải mã ngược.'),
('146 test passed có chứng minh hệ thống không còn lỗi?', 'Không. Test xác nhận những trường hợp đã bao phủ. Kiểm tra bổ sung đã tái hiện lỗi tiền lớn ở API danh sách: 9999999999999999.99 trở thành 1E+16, trong khi API chi tiết vẫn trả đúng. Cần sửa đường xử lý JSON của danh sách và thêm test hồi quy. Không khẳng định lỗi đã được sửa khi chưa có thay đổi và kiểm chứng.'),
('Vì sao dùng NUMERIC/Decimal mà vẫn có lỗi tiền lớn?', 'NUMERIC bảo toàn giá trị trong database và Decimal bảo toàn các phép tính. Tuy nhiên, API danh sách tổng hợp JSON rồi bộ giải mã mặc định có thể chuyển số thập phân sang float, làm mất độ chính xác trước khi model trả response. Độ chính xác phải được giữ xuyên suốt cả đường dữ liệu, không chỉ ở cột database.'),
('Test có làm hỏng dữ liệu demo không?', 'Bộ test HTTP tạo schema tên ngẫu nhiên, nạp schema và seed vào đó rồi xóa riêng schema khi kết thúc. Nó không chuẩn bị sẵn dữ liệu cho app trong schema mặc định. Vì vậy, test thành công không đồng nghĩa Swagger đã có dữ liệu để demo.'),
('Có cần frontend hay tích hợp AI/thanh toán thật không?', 'Đề yêu cầu REST API, Swagger, dữ liệu và chỉ số; không bắt buộc frontend. Nhóm dùng Swagger để demo. Việc gọi mô hình AI và xử lý giao dịch với cổng thanh toán nằm ngoài phạm vi hiện tại.'),
('Khi dữ liệu tăng lớn thì cải thiện gì?', 'Bản tham chiếu tính chỉ số bằng Python, phù hợp quy mô bài tập. Với dữ liệu lớn, nhóm sẽ đưa aggregation về PostgreSQL, kiểm tra execution plan và index rồi đo tải. Nhóm chưa khẳng định đã kiểm chứng hiệu năng production.'),
]


def shade(cell, fill):
    pr = cell._tc.get_or_add_tcPr()
    item = OxmlElement('w:shd'); item.set(qn('w:fill'), fill); pr.append(item)


def table(doc, headers, rows):
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'
    for cell, label in zip(t.rows[0].cells, headers):
        cell.text=label; shade(cell,'203864')
        for run in cell.paragraphs[0].runs:
            run.font.color.rgb=RGBColor.from_string('FFFFFF'); run.bold=True
    repeat=OxmlElement('w:tblHeader'); t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for i,row in enumerate(rows):
        cells=t.add_row().cells
        for cell,value in zip(cells,row):
            cell.text=str(value)
            if i%2==0:shade(cell,'EFF4FA')
        keep=OxmlElement('w:cantSplit'); t.rows[-1]._tr.get_or_add_trPr().append(keep)
    doc.add_paragraph()
    return t


def paragraph(doc, value, bold=False, style=None):
    p=doc.add_paragraph(style=style); p.add_run(value).bold=bold
    return p


def code(doc, value):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(9)
    p.paragraph_format.left_indent=Inches(.12)
    p.paragraph_format.keep_together=True
    pr=p._p.get_or_add_pPr(); sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'F0F3F7');pr.append(sh)
    run=p.add_run(value);run.font.name='Consolas';run.font.size=Pt(9)
    return p


def example(doc, value):
    code(doc,json.dumps(value,ensure_ascii=False,indent=2))


def main():
    d=Document()
    sec=d.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
    sec.top_margin=sec.bottom_margin=Inches(.72)
    sec.left_margin=sec.right_margin=Inches(.8)
    normal=d.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10.5)
    normal.paragraph_format.line_spacing=1.12;normal.paragraph_format.space_after=Pt(6)
    lang=OxmlElement('w:lang');lang.set(qn('w:val'),'vi-VN');normal.element.get_or_add_rPr().append(lang)
    for name,size in [('Title',28),('Heading 1',19),('Heading 2',14),('Heading 3',11)]:
        st=d.styles[name];st.font.name='Arial';st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string('203864')
        st.paragraph_format.keep_with_next=True
    d.core_properties.title='Genie Vina – Kịch bản thuyết trình và demo'
    d.core_properties.subject='Lời nói tiếng Việt cho 13 slide tiếng Anh, demo và hỏi–đáp'
    d.core_properties.language='vi-VN'
    header=sec.header.paragraphs[0];header.text='G04  |  GENIE VINA  |  TÀI LIỆU NGƯỜI THUYẾT TRÌNH'
    header.runs[0].font.size=Pt(8);header.runs[0].font.color.rgb=RGBColor.from_string('61748B')
    footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run('Genie Vina  •  Trang ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    for run in footer.runs:run.font.size=Pt(8)
    d.add_paragraph('GENIE VINA',style='Subtitle')
    d.add_paragraph('Kịch bản thuyết trình\nvà demo dự án',style='Title')
    paragraph(d,'API chỉ số vận hành dịch vụ Connext GNOM',True)
    paragraph(d,'Lời nói tiếng Việt • Đồng bộ với 13 slide tiếng Anh bản trực quan')
    paragraph(d,'Dành cho: Nhóm G04 – KITS 2026')
    paragraph(d,'Thành viên: ______________________________________________')
    paragraph(d,'Ngày trình bày: ___________________________________________')
    d.add_heading('Cách sử dụng tài liệu',1)
    paragraph(d,'Đọc trước để hiểu mạch trình bày, sau đó tập nói bằng ý của mình. Phần “Lời nói gợi ý” có thể dùng để luyện; phần “Chỉ vào slide” là hướng dẫn thao tác, không đọc thành lời.')
    paragraph(d,'Thời lượng gợi ý: 8–9 phút giải thích slide và 3–4 phút demo. Nếu chỉ có 10 phút, dùng demo rút gọn ở phần 3. Tên người nói cần do nhóm tự điền, không gán đóng góp chưa được xác nhận.')
    paragraph(d,'Trạng thái cần nhớ: 146 test hiện có từng đạt; lỗi mất độ chính xác của số tiền rất lớn trong API danh sách đơn vẫn chưa được sửa ở thời điểm soạn. Không trình bày kết quả test như bằng chứng không còn lỗi.')
    d.add_heading('Nội dung',1)
    for line in ['1. Phân công và mạch trình bày','2. Lời thuyết trình theo từng slide','3. Chuẩn bị và demo Swagger','4. Câu hỏi dự kiến và câu trả lời','5. Checklist trước khi lên trình bày']:
        paragraph(d,line)
    d.add_page_break()
    d.add_heading('1. Phân công và mạch trình bày',1)
    table(d,['Người phụ trách','Phần đề xuất','Thời lượng'],[
        ['A – điền tên thật','Mở đầu, bài toán, ERD (slide 1, 2, 4)','1,5–2 phút'],
        ['B – điền tên thật','API, đơn hàng, AI và trạng thái (slide 6, 8)','1–1,5 phút'],
        ['C – điền tên thật','Chỉ số và nguồn dữ liệu (slide 9, 10)','1,5–2 phút'],
        ['D – điền tên thật','Kiến trúc, thiết kế, phân quyền, test (slide 3, 5, 7, 11)','2–2,5 phút'],
        ['E – điền tên thật','Điều phối demo và bàn giao (slide 12, 13)','3–4 phút']])
    paragraph(d,'Cách phân công trên bám chuyên môn nhưng có nhiều lần đổi người. Khi trình bày ngắn, có thể chia theo cụm slide liên tiếp 1–3 / 4–6 / 7–8 / 9–11 / 12–13 để chuyển tiếp gọn hơn. Nhóm thống nhất cách chia thực tế trước buổi trình bày.')
    paragraph(d,'Mạch cần giữ: vấn đề → kiến trúc và dữ liệu → quy tắc nghiệp vụ → chỉ số → kiểm chứng → demo → bàn giao.',True)
    paragraph(d,'Nguyên tắc diễn đạt: nêu lựa chọn, giải thích lý do và đưa một ví dụ. Khi thao tác demo, nói trước điều gì sẽ xảy ra rồi chỉ vào kết quả thực tế. Không đọc từng dòng code hoặc từng trường trong ERD.')
    d.add_heading('2. Lời thuyết trình theo từng slide',1)
    for i,(title,topic,duration,cue,speech,transition) in enumerate(SCRIPT,1):
        d.add_heading(f'Slide {i:02} — {topic}',2)
        paragraph(d,f'Tên trên PowerPoint: {title} | Thời gian: {duration}')
        paragraph(d,'Chỉ vào slide: '+cue,True)
        d.add_heading('Lời nói gợi ý',3)
        for line in speech:paragraph(d,line)
        paragraph(d,'Chuyển ý: '+transition)
    d.add_page_break()
    d.add_heading('3. Chuẩn bị và demo Swagger',1)
    d.add_heading('3.1. Chuẩn bị môi trường',2)
    paragraph(d,'Chạy từ thư mục gốc repository. Mở Docker Desktop trước. Bộ test tự xóa schema kiểm thử, vì vậy database của ứng dụng cần được chuẩn bị riêng để demo Swagger.')
    code(d,'docker compose up -d --wait db')
    paragraph(d,'Kiểm tra schema mặc định đã có bảng customers hay chưa:')
    code(d,'docker compose exec -T db psql -U postgres -d genie_vina -c "SELECT to_regclass(\'public.customers\');"')
    paragraph(d,'Chỉ khi kết quả trống và database dành cho demo đang rỗng, nạp schema và seed bằng các lệnh sau. Không chạy lại schema vào database đã có bảng; seed từ chối khi bảng nghiệp vụ đã có dữ liệu.')
    code(d,'docker compose exec -T db psql -U postgres -d genie_vina -v ON_ERROR_STOP=1 < database/schema.sql\n.venv/bin/python scripts/generate_seed.py --output database/seed.sql\ndocker compose exec -T db psql -U postgres -d genie_vina -v ON_ERROR_STOP=1 < database/seed.sql')
    paragraph(d,'Nếu dùng database cũ đã có dữ liệu, giữ dữ liệu và áp dụng migration bổ sung bảng thu hồi token; lệnh này có thể áp dụng lại:')
    code(d,'docker compose exec -T db psql -U postgres -d genie_vina -v ON_ERROR_STOP=1 < database/migrations/001_revoked_tokens.sql')
    paragraph(d,'Bảo đảm .env có JWT_SECRET đủ tối thiểu 32 byte. Nếu chưa có, sinh bằng lệnh dưới và điền giá trị vào .env; không đưa secret hoặc token thật lên slide/Git.')
    code(d,".venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(48))'")
    paragraph(d,'Khởi động FastAPI với database của Docker Compose; biến môi trường ở đầu lệnh ưu tiên hơn DATABASE_URL trong .env:')
    code(d,"DATABASE_URL='postgresql://postgres:local-demo-only@127.0.0.1:54329/genie_vina' .venv/bin/uvicorn app.main:app --reload --env-file .env")
    paragraph(d,'Mở http://127.0.0.1:8000/docs. Các bước sau thực hiện trên Swagger. Mật khẩu DemoOnly!2026 và tài khoản miền .invalid chỉ dùng cho dữ liệu demo.')
    d.add_heading('3.2. Luồng demo chính',2)
    steps=[
        ('Bước 1 — Đăng nhập ADMIN','POST /api/auth/login',{'email':'admin@example.invalid','password':'DemoOnly!2026'},'Kỳ vọng 200. Copy data.accessToken vào Authorize. Nói: “Hệ thống cấp JWT để xác thực các request tiếp theo.”'),
        ('Bước 2 — Xem số liệu seed','GET /api/metrics/summary và GET /api/metrics/daily',None,'Điền from=2026-10-26, to=2026-11-24. Thực hiện trước khi tạo thêm dữ liệu. Số liệu cố định bên dưới chỉ khớp khi database mới nạp seed mặc định, chưa bị chỉnh sửa.'),
        ('Bước 3 — Tạo khách','POST /api/customers',{'customerCode':'DEMO-LIVE-001','name':'Demo Customer','country':'VN','signupMethod':'EMAIL','signedUpAt':'2026-11-24T09:00:00+07:00'},'Kỳ vọng 201. Ghi lại data.id làm CUSTOMER_ID. Nếu chạy lại, đổi customerCode để tránh trùng. Nói: “Mã khách là duy nhất và khách phải tồn tại trước khi tạo đơn.”'),
        ('Bước 4 — Tạo đơn','POST /api/orders',{'customerId':61,'packageName':'Basic','amount':'500000.00'},'Thay 61 bằng CUSTOMER_ID thật. Kỳ vọng 201 và status=PENDING. Ghi lại data.id làm ORDER_ID. Đơn chưa được tính vào doanh thu.'),
        ('Bước 5 — Thanh toán','PATCH /api/orders/{id}/status',{'newStatus':'PAID','reason':'Demo payment confirmed'},'Điền id=ORDER_ID thật. Kỳ vọng 200; response là bản ghi lịch sử. Tiếp tục GET /api/orders/{id}/status-history để chỉ ra previousStatus, newStatus, changedBy, reason, changedAt.'),
        ('Bước 6 — Báo cáo ngày demo','GET /api/metrics/summary và GET /api/metrics/daily',None,'Điền from=to=ngày hiện tại theo giờ Việt Nam. Thanh toán dùng thời điểm server nên không xuất hiện trong kỳ seed cũ. So với trước khi thanh toán, doanh thu tăng 500.000 đồng nếu không có giao dịch khác.'),
        ('Bước 7 — Hoàn tiền','PATCH /api/orders/{id}/status',{'newStatus':'REFUNDED','reason':'Demo full refund'},'Kỳ vọng 200. Xem lại summary cùng ngày: revenue giảm 500.000, refundAmount tăng 500.000 và refundCount tăng 1 nếu không có giao dịch khác. Vì đã chuyển REFUNDED, không chuyển tiếp về PAID được.'),
        ('Bước 8 — Thử trạng thái sai','PATCH /api/orders/{id}/status',{'newStatus':'PAID','reason':'Invalid reverse transition demo'},'Kỳ vọng 400. Nói: “Request hợp lệ về định dạng nhưng bị từ chối vì vi phạm luồng nghiệp vụ.”'),
        ('Bước 9 — Kiểm tra VIEWER','POST /api/auth/login',{'email':'viewer@example.invalid','password':'DemoOnly!2026'},'Kỳ vọng 200; thay token trong Authorize. GET /api/orders thành công. Thử POST /api/orders với dữ liệu bước 4 nhận 403. Không dùng token ADMIN cũ để kiểm tra vai trò VIEWER.'),
        ('Bước 10 — Logout và dùng lại token','POST /api/auth/logout',None,'Kỳ vọng 200. Giữ nguyên token vừa logout trong Authorize rồi GET /api/orders: nhận 401. Nói: “Token bị thu hồi dù chưa hết hạn.”'),
    ]
    for title,route,payload,result in steps:
        d.add_heading(title,3);paragraph(d,route,True)
        if payload is not None:example(d,payload)
        paragraph(d,result)
    d.add_heading('Số liệu để đối chiếu ở bước 2',3)
    dataset=build_dataset(); m=calculate_summary(dataset['customers'],dataset['orders'],Window(date(2026,10,26),date(2026,11,24)))
    table(d,['Chỉ số','Kết quả seed mặc định'],[
        ['Khách trả phí / lần đầu / thanh toán lại',f"{m['payingCustomers']} / {m['firstTimeCustomers']} / {m['returningCustomers']}"],
        ['Đăng ký hiện tại / kỳ trước',f"{m['newRegistrations']} / {m['previousRegistrations']}"],
        ['Tỷ lệ thay đổi',str(m['registrationGrowthPercent'])+'%'],
        ['Doanh thu',str(m['revenue'])+' VND'],['Trung bình ngày',str(m['averageDailyRevenue'])+' VND'],
        ['Hoàn tiền / số đơn',str(m['refundAmount'])+' VND / '+str(m['refundCount'])],
        ['Daily','Đủ 30 ngày; 24/11/2026 có doanh thu 0']])
    d.add_heading('3.3. Phần mở rộng nếu còn thời gian',2)
    paragraph(d,'Ghi nhận một kết quả AI dưới token ADMIN/OPERATOR. Dùng CUSTOMER_ID thực tế thay cho 61:')
    example(d,{'customerId':61,'type':'QUOTE'})
    paragraph(d,'POST /api/ai-results trả 201. GET /api/ai-results?customerId=<ID>&type=QUOTE để tra cứu. Giải thích một dòng là một báo giá; không phải gọi AI thực tế. Có thể thử DELETE /api/customers/{id} với token ADMIN: khách vừa có đơn sẽ bị từ chối 409.')
    paragraph(d,'Nếu cần rút ngắn còn 2 phút: chuẩn bị trước khách/đơn PENDING, chỉ demo chuyển PAID → lịch sử → REFUNDED → chuyển ngược nhận 400. Mở sẵn báo cáo và kết quả test, không gõ lệnh cài đặt trong lúc thuyết trình.')
    d.add_heading('3.4. Cho xem kết quả test',2)
    code(d,"TEST_DATABASE_URL='postgresql://postgres:local-demo-only@127.0.0.1:54329/genie_vina' .venv/bin/python -m pytest -q")
    paragraph(d,'Lần kiểm chứng hiện có: 146 passed, không skipped. Nếu chạy live, đọc kết quả thực tế. Một cảnh báo deprecation từ TestClient/httpx không phải test thất bại. Nếu có skipped do thiếu TEST_DATABASE_URL thì chưa chạy đầy đủ test HTTP.')
    d.add_heading('3.5. Khi demo gặp lỗi',2)
    table(d,['Dấu hiệu','Cách xử lý'],[
        ['Không mở được /docs','Kiểm tra uvicorn có chạy không, cổng 8000 và lỗi startup trên Terminal.'],
        ['Database unavailable / 503','Kiểm tra docker compose ps và DATABASE_URL trỏ đúng cổng 54329.'],
        ['Undefined table / dữ liệu không có','Database app chưa nạp schema/seed; test trước đó chỉ tạo schema tạm. Chuẩn bị trước buổi demo.'],
        ['401 ngay sau login','Copy đúng data.accessToken; Authorize chỉ điền token khi Swagger dùng HTTP Bearer. Kiểm tra đã thay token chưa.'],
        ['403 khi cần thao tác ghi','Đang dùng VIEWER. Đăng nhập ADMIN/OPERATOR và thay token.'],
        ['409 khi tạo khách','Đổi customerCode; không xóa dữ liệu cũ để cố chạy lại.'],
        ['400 khi chuyển trạng thái','Đơn đã chuyển trước đó hoặc luồng không hợp lệ. Tạo đơn PENDING mới nếu cần demo lại.'],
        ['Thanh toán không xuất hiện trong báo cáo','Đổi from/to sang ngày thanh toán thật theo giờ Việt Nam; không dùng kỳ seed cũ.']])
    d.add_page_break()
    d.add_heading('4. Câu hỏi dự kiến và câu trả lời',1)
    paragraph(d,'Trả lời thẳng vấn đề trong 20–40 giây. Sau đó bổ sung một ví dụ nếu được hỏi sâu. Đây là câu trả lời dự phòng, không phải phần cần đọc hết khi trình bày.')
    for i,(question,answer) in enumerate(QA,1):
        d.add_heading(f'{i:02}. {question}',2)
        paragraph(d,answer)
    d.add_heading('5. Checklist trước khi lên trình bày',1)
    for item in [
        'Điền tên nhóm và phân công người nói thật; thống nhất cách chuyển người.',
        'Mở bản PowerPoint 13 slide trực quan và kiểm tra font/biểu đồ trên máy trình chiếu.',
        'Bật Docker, chuẩn bị database ứng dụng, .env và FastAPI; mở Swagger.',
        'Đối chiếu số liệu seed trước khi tạo thêm dữ liệu; nắm rõ from/to và ngày demo.',
        'Chuẩn bị mã khách chưa trùng; ghi CUSTOMER_ID/ORDER_ID từ response, không đoán ID.',
        'Tập thay token ADMIN/VIEWER và giữ nguyên token sau logout để kiểm tra 401.',
        'Chạy test đầy đủ với TEST_DATABASE_URL và lưu kết quả dự phòng.',
        'Nắm rõ lỗi tiền lớn chưa sửa; không khẳng định production-ready hoặc không còn lỗi.',
        'Hoàn tất review PR độc lập trước merge; kiểm tra tài liệu mới đã được đưa lên GitHub khi cần nộp.',
        'Luyện một lần có bấm giờ; khi trả lời câu hỏi, dùng lựa chọn → lý do → ví dụ.']:
        paragraph(d,'☐ '+item)
    d.add_heading('Tài liệu tham chiếu của dự án',2)
    for item in ['PowerPoint: docs/Genie-Vina.pptx','ERD: docs/erd.md | API: docs/api.md | Hướng dẫn chạy: README.md','Đối chiếu yêu cầu: docs/acceptance.md | Biên bản kiểm chứng: docs/validation.md','Nguồn dữ liệu: scripts/generate_seed.py | Công thức: app/metrics.py','GitHub: https://github.com/huynhat2004/G04-GenieVina-KITS','PR bàn giao: https://github.com/huynhat2004/G04-GenieVina-KITS/pull/5']:
        paragraph(d,item)
    dest=ROOT/'docs/Genie-Vina-Kich-ban-thuyet-trinh.docx'
    d.save(dest)
    reopened=Document(dest)
    all_text='\n'.join(p.text for p in reopened.paragraphs)
    assert sum(p.style.name=='Heading 2' and p.text.startswith('Slide ') for p in reopened.paragraphs)==13
    assert len(QA)==24
    assert all(title in all_text for title,*_ in QA)
    assert len(reopened.tables)==3
    print(f'Created {dest.name}: 13 slide scripts, 10 demo steps, 24 Q&As, {len(reopened.paragraphs)} paragraphs, {len(reopened.tables)} tables.')


if __name__=='__main__':
    main()
