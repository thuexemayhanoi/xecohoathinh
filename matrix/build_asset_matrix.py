#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSET-MATRIX Xe Co Hoat Hinh: 1609 tai san. Chi tieu le cong = 1509,
bo sung 100 dao cu (350 thay vi 250) de dat moc toi thieu 1609."""
import csv, os, re, unicodedata
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

OUT = os.path.expanduser("~/workspace/xecohoathinh")
PRIORITY = {"XE01","XE06","XE12","XE16","XE21","XE28","XE31","XE36","XE41","XE47"}

# code, tieu de, noi chinh, vat chu dao (luat/gag), chi tiet noi phu
EPS = [
("XE01","Mũ rơi, xe chạy mất!","Sân tiệm cắt tóc","cây chổi dựng","cổng sân tiệm và hàng ghế chờ"),
("XE02","Xi nhan mọc trên tai","Ngõ nhỏ phố cổ","quán bánh đầu ngõ","ngã rẽ về nhà Tú"),
("XE03","Cái mũ đòi nghỉ phép","Tiệm rửa xe","võng tí hon trên vành mũ","khu tắm bọt rửa xe"),
("XE04","Đội nhầm mũ xe giao hàng","Phố cổ giao hàng","máy in tem giao hàng","đỉnh núi nơi nhận hàng"),
("XE05","Xe bé bằng hạt đỗ","Sân nhà Tú","kính lúp soi xe","mái lều sân nhà"),
("XE06","Khách thuê xe là một cái bóng","Quầy thuê xe Nguyễn Tú","dãy ô che nắng","vùng bóng gà giữa phố nắng"),
("XE07","Trả xe trước khi thuê","Quầy thuê xe Nguyễn Tú","hộp xe chưa bóc","ao vịt và phố diễu hành"),
("XE08","Cọc một tiếng ngáy","Nhà nghỉ ven đường","lọ thủy tinh đựng tiếng ngáy","quầy lễ tân nhà nghỉ"),
("XE09","Thuê xe theo mét","Tiệm xe thước dây","cuộn thước dây khổng lồ","tang quay cuộn yên xe"),
("XE10","Chìa khóa chọn khách","Bãi xe ngoài trời","chiếc ô che xe của bà cụ","hàng xe phơi mưa"),
("XE11","Con đèo bị tuột khóa kéo","Đèo Mây","khóa kéo áo núi","trạm xăng trong túi áo núi"),
("XE12","Đường tắt dài nhất thế giới","Ngã ba đường tắt","biển báo đường tắt mọc dài","giỏ xe nơi vẹt nấp"),
("XE13","Dốc trôi về sân nhà","Bản trên núi","tấm ván kê chân chống","ruộng bậc thang và quán nước"),
("XE14","Đoàn phượt mất khúc cua","Đèo Sương","máy ảnh lấy đường cong","căn bếp bị đường thẳng ôm trọn"),
("XE15","Cầu treo sợ độ cao","Thung lũng cầu treo","gương xe phản chiếu vực","đồng cỏ dưới thung lũng"),
("XE16","Săn mây bị mây săn","Đỉnh núi săn mây","máy ảnh của mây","hai hàng mây xếp chụp tập thể"),
("XE17","Mưa riêng cho từng xe","Trạm nghỉ đường đèo","áo mưa mã số xe","vườn rau đang khô"),
("XE18","Gió có số lùi","Đồng cỏ thả diều","quạt gió trên mũ","bao đựng lá sân vừa quét"),
("XE19","Sương mù bán theo cân","Chợ vùng cao","lát sương thái dày","kho lạnh ép viên sương"),
("XE20","Mặt trời mắc vào gương","Bờ biển bình minh","gương xe giữ mặt trời","ngọn hải đăng ven biển"),
("XE21","Đảo chạy trốn khách du lịch","Bến phà ra đảo","lược chải tán dừa","hòn đảo tóc dừa ngoài khơi"),
("XE22","Xe máy bị say sóng","Phà biển","bong bóng ợ của xe trên mũ","giỏ xe biến đồ thành đồ biển"),
("XE23","Bãi đỗ xe dưới đáy biển","Rạn san hô","vé giữ xe vỏ sò","khu đỗ tám chân của cua"),
("XE24","Chiếc phao muốn làm bánh xe","Bãi tắm","phao vịt gắn trục bánh","bè đồ bơi vào bờ"),
("XE25","Bản đồ kho báu trên lốp","Đảo Cát","dấu X in trên cát","rương kho báu chứa bơm"),
("XE26","Cây xăng bán ngày hôm qua","Trạm xăng xưa","cột bơm xăng quá khứ","quầy trả tiền của thợ vá lốp"),
("XE27","Gửi xe qua một mùa đông","Bãi xe thời gian","khăn len xe tự đan","sân khấu ban nhạc của xe"),
("XE28","Tắc đường vì chính mình","Ngã tư giờ hẹn","bằng lái của hai mươi Tú","hàng xe bản sao dài vô tận"),
("XE29","Tour ngắm khủng long bằng gương hậu","Rừng cổ đại","gương hậu cổng quá khứ","đàn khủng long con bám xe vàng"),
("XE30","Chiếc xe già đi theo cây số","Xưởng máy phố xưa","kính lão của xe già","góc kể chuyện phố xưa"),
("XE31","Vá lốp trên Mặt Trăng","Trạm mặt trăng","lỗ thủng bóc như miếng dán","cửa sổ ngắm sao từ lỗ thủng"),
("XE32","Khách sao Hỏa trả bằng trọng lực","Tiệm xe Nguyễn Tú","đồng xu trọng lực sao Hỏa","quầy lún xuống sàn"),
("XE33","Đường vành đai sao Thổ","Trạm vũ trụ vành đai","bát phở vòng hành","quán phở sao Thổ quay vòng"),
("XE34","Bảo hiểm thiên thạch","Gara quỹ đạo","đèn pha làm hành tinh mẹ","quả cầu trưng bày cấm đỗ vệ tinh"),
("XE35","Trạm sạc bằng lời ru","Khách sạn sao","khóa chống trộm ôm như gấu bông","phòng ngủ sạc pin cho xe điện"),
("XE36","GPS mê ăn vặt","Phố cổ hàng bánh","màn hình GPS bụng đói","túi bánh treo xe dẫn đoàn"),
("XE37","Quán phở đổ vào bình xăng","Chợ đêm phở","ống pô phun sợi phở","vườn tre cuối phố đêm"),
("XE38","Bánh mì dài bằng chuyến đi","Lò bánh mì","ổ bánh mì dài qua ba phố","quảng trường bánh quấn vòng"),
("XE39","Chợ nổi bán tiếng động cơ","Chợ nổi miền sông nước","vợt vớt tiếng xe","ghe hàng sinh tố"),
("XE40","Cà phê làm xe thức trắng","Quán đèo đêm","giọt cà phê vào lịch trình","trại đêm đón bình minh bằng đèn pha"),
("XE41","Lều một người chứa cả đoàn","Bãi trại ven rừng","cốp xe nối hành lang khách sạn","hành lang ba tầng trong lều"),
("XE42","Túi ngủ chở khách đi lạc","Rừng thông cắm trại","túi ngủ móc chìa xe","gara đồ chơi của em út"),
("XE43","Bếp dã ngoại nấu ra phụ tùng","Bờ suối dã ngoại","nồi nấu ra bugi","xe đồ chơi thiếu bữa tối"),
("XE44","Đàn muỗi mê xe điện","Bìa rừng đêm","ổ sạc muỗi cắm vòi","biển chỉ lối đèn muỗi"),
("XE45","Đốt lửa bằng biển số","Đồi cỏ lửa trại","số 8 đỏ rực trên biển xe","nồi súp hâm bằng số điện thoại"),
("XE46","Khách sạn gấp vừa cốp xe","Sảnh khách sạn lưu niệm","nam châm hình Trái Đất","tháp ngắm cảnh chen giữa hai phòng"),
("XE47","Hộ chiếu cho bánh trước","Cửa khẩu tí hon","hộ chiếu vân lốp","bàn mực lăn bánh chụp vân"),
("XE48","Bưu thiếp gửi cả người","Bưu điện phố","tấm bưu thiếp dán tem","khe thư nhà mẹ Tú"),
("XE49","Tour tham quan bên trong động cơ","Xưởng du lịch động cơ","thang máy trên bugi","thang đo dầu leo theo vạch chia"),
("XE50","Về nhà bằng nút tìm xe","Quảng trường quê nhà","chìa khóa bấm tìm xe","ngõ nhà Tú rục rịch kéo đến"),
]
ROLES = {  # vai rieng theo spec, dung 71
"XE01":["Khách tóc dựng cùng kiểu","Thợ cắt tóc sân tiệm"],"XE02":["Cô bán bánh đầu ngõ"],
"XE03":["Thợ rửa xe tắm bọt"],"XE04":["Cô nhận hàng đỉnh núi","Shipper mũ giao hàng"],
"XE05":["Bà của Tú sân nhà"],"XE06":["Khách bóng thuê xe","Gà trống đổ bóng giữa phố"],
"XE07":["Khách ngày mai trả xe sớm","Vịt dẫn đoàn diễu hành"],"XE08":["Chủ nhà nghỉ giữ lọ ngáy","Khách ngủ ngáy rung cửa kính"],
"XE09":["Chủ tiệm thước dây đo yên","Khách đi nửa mét ngồi ghế con"],"XE10":["Bà cụ che mưa cho xe","Khách mê đánh bóng yên xe"],
"XE11":["Núi mặc áo khóa kéo"],"XE12":["Vẹt nói sắp tới chưa","Bác dẫn đường ngã ba"],
"XE13":["Bà bán ngô quán nước"],"XE14":["Nhiếp ảnh gia lấy đường cong"],"XE15":["Cầu treo sợ độ cao"],
"XE16":["Mây nhiếp ảnh săn phượt thủ","Mây trợ lý cầm đèn flash"],"XE17":["Chủ vườn rau khô thuê xe theo vụ"],
"XE18":["Trưởng đoàn tóc giả bay","Em nhỏ thả diều đồng cỏ"],"XE19":["Cô bán sương theo cân"],
"XE20":["Người giữ hải đăng hứng nắng"],"XE21":["Đảo tóc dừa chạy trốn","Thuyền trưởng phà ra đảo"],
"XE22":["Cá dép đòi bơi về","Thủy thủ phà biển"],"XE23":["Cua giữ xe đáy biển","Khách lặn tám chân"],
"XE24":["Phao vịt muốn làm bánh xe"],"XE25":["Người giữ rương kho báu lốp"],
"XE26":["Thợ vá lốp cây xăng xưa"],"XE27":["Nhân viên giữ xe thời gian","Nghệ sĩ trống ban nhạc xe"],
"XE28":["Người hẹn Tú ở ngã tư"],"XE29":["Khủng long mẹ thò đầu qua gương","Khủng long con bám xe vàng"],
"XE30":["Thợ máy phố xưa kể chuyện"],"XE31":["Chủ trạm mặt trăng thu tiền cửa sổ"],
"XE32":["Khách sao Hỏa trả trọng lực"],"XE33":["Bà bán phở vành đai sao Thổ"],
"XE34":["Đá con thiên thạch đòi đền","Đá ông họ hàng thiên thạch"],"XE35":["Lễ tân khách sạn sao ru xe ngủ"],
"XE36":["GPS háu ăn bụng đói","Cô bán bánh rong phố cổ"],"XE37":["Đầu bếp phở chợ đêm"],
"XE38":["Thợ bánh lò bánh mì dài","Khách cuối hàng xin pa tê"],"XE39":["Bác lái đò vớt tiếng xe","Chủ ghe hàng sinh tố"],
"XE40":["Cô pha cà phê quán đèo"],"XE41":["Lễ tân trong cốp xe","Khách cắm trại lạc hành lang"],
"XE42":["Em út chủ gara đồ chơi"],"XE43":["Đầu bếp dã ngoại bờ suối"],
"XE44":["Muỗi đầu đàn mê điện"],"XE45":["Quản trò lửa trại đồi cỏ"],
"XE46":["Chủ khách sạn gấp trong cốp"],"XE47":["Cán bộ cửa khẩu tí hon"],
"XE48":["Nhân viên bưu điện dán tem"],"XE49":["Hướng dẫn viên tour động cơ","Thợ lau que thăm dầu"],
"XE50":["Mẹ Tú đội mũ xe bay tới"],
}
assert sum(len(v) for v in ROLES.values()) == 71

rows = []
def slug(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ","d").replace("Đ","D")
    return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")[:60]

LIC_NEW = "Tự tạo nội bộ dự án; kiểm tra quyền trước khi xuất bản"
def add(prefix, loai, name, desc, ep, stage, chung, source, folder, ext, lic=LIC_NEW):
    n = sum(1 for r in rows if r["prefix"]==prefix)+1
    aid = f"{prefix}-{n:03d}"
    pri = "Mở màn (ưu tiên)" if ep in PRIORITY else ("Chung toàn series" if ep=="CHUNG" else "Lô sau")
    rows.append(dict(prefix=prefix, ID=aid, **{"Loại":loai,"Tên tài sản":name,"Mô tả cụ thể":desc,
        "Tập sử dụng":ep,"Cảnh/giai đoạn":stage,"Dùng chung/riêng":chung,"Ưu tiên":pri,
        "Nguồn":source,"Giấy phép":lic,"Đường dẫn dự kiến":f"assets/{folder}/{aid}_{slug(name)}.{ext}",
        "Phiên bản":"v1","Trạng thái":"QUEUED","QA":"","Ghi chú":"Chưa chấm"}))

# 1. NHAN VAT 74
add("NV","Nhân vật","Tú — nhân vật chính mũ xanh ngọc xe vàng",
    "Tóc đen chỏm dựng, mày linh hoạt, cười tinh nghịch; áo khoác vàng, áo trong trắng, khăn xanh ngọc, quần túi hộp xám than, giày xanh trắng; rig tách Tú/mũ/xe, đủ tay chân, khối bo góc 3D","CHUNG","Mọi cảnh","Chung",
    "Tạo mới theo nhận diện spec; khung rig tham khảo bong/bi-video (chỉ đọc)","nhan-vat","py")
add("NV","Nhân vật","Na — giỏi gỡ rối","Vai phụ thường xuyên, người tìm luật gỡ rối cho Tú; chỉ xuất hiện khi chuyện cần","CHUNG","Cảnh gỡ rối","Chung",
    "Tạo mới; rig tham khảo bong (chỉ đọc)","nhan-vat","py")
add("NV","Nhân vật","Bắp — mê ăn","Vai phụ thường xuyên, gag ẩm thực; chỉ xuất hiện khi chuyện cần","CHUNG","Cảnh gag ăn uống","Chung",
    "Tạo mới; rig tham khảo bong (chỉ đọc)","nhan-vat","py")
for code,title,place,obj,detail in EPS:
    for role in ROLES[code]:
        add("NV","Nhân vật",f"{role} ({code})",
            f"Thiết kế riêng tập {code} «{title}» tại {place}; gắn với {obj}; không dùng lại nguyên hình ở tập khác",
            code,"Vai riêng của tập","Riêng","Tạo mới theo đề cương "+code,"nhan-vat","py")

# 2. BOI CANH 100 = 2/tap
for code,title,place,obj,detail in EPS:
    add("BC","Bối cảnh",f"{place} — toàn cảnh mở màn {code}",
        f"Phim trường blocky bo góc cho «{title}»: bố cục dọc 1080×1920, điểm nhấn {obj}, chừa khoảng diễn cho Tú và xe trên mũ",
        code,"Mở 0–3 giây","Riêng","Tạo mới; bố cục tham khảo bi-video (chỉ đọc)","boi-canh","py")
    add("BC","Bối cảnh",f"{detail.capitalize()} — góc gỡ/chốt {code}",
        f"Khu vực phụ của {place} dùng cho đoạn gỡ rối và cú hài cuối «{title}», chi tiết khác góc mở màn để tránh lặp hình",
        code,"Gỡ rối + chốt hài","Riêng","Tạo mới theo đề cương "+code,"boi-canh","py")

# 3. PHUONG TIEN 80
add("PT","Phương tiện","Xe tay ga vàng kem của Tú (xe thật)",
    "Yên đen, hai gương, thân bo góc; bản xe thật Tú lái ngoài đường, dùng chung nhận diện với xe trên mũ nhưng không tính trùng khi xe diễn xuất",
    "CHUNG","Mọi cảnh lái xe","Chung","Tạo mới theo nhận diện spec","phuong-tien","py")
add("PT","Phương tiện","Xe tay ga vàng kem tí hon trên đỉnh mũ",
    "Dài xấp xỉ nửa bề ngang đầu tính cả tóc, hai bánh quay được, nhún được, không che mặt Tú; rig riêng tháo khỏi mũ được",
    "CHUNG","Mọi cảnh","Chung","Tạo mới theo nhận diện spec","phuong-tien","py")
veh_states = ["bản đậu chờ khách","bản đang chạy gag chính","bản biến dạng theo luật tập"]
for i,(code,title,place,obj,detail) in enumerate(EPS):
    add("PT","Phương tiện",f"Xe khách/đoàn tại {place.lower()} — {veh_states[i%3]} ({code})",
        f"Phương tiện riêng «{title}»: màu/dáng khác xe Tú, chức năng gắn {obj} để luật tập tác động trực tiếp lên hành trình",
        code,"Hành trình chính","Riêng","Tạo mới; khung xe tham khảo bong (chỉ đọc)","phuong-tien","py")
extra_veh = [
 ("Xe thuê bóng chạy trên vùng tối nối liền","XE06"),("Xe trả trước một ngày còn nguyên hộp","XE07"),
 ("Xe yên dài theo mét đường đã mua","XE09"),("Xe đoàn phượt bánh vuông mất đường cong","XE14"),
 ("Xe phà chở đoàn ra đảo tóc dừa","XE21"),("Xe lạch bạch gắn phao vịt đòi tắm","XE24"),
 ("Xe bản sao của Tú xếp hàng ngã tư","XE28"),("Xe già mọc ria mép đeo kính lão","XE30"),
 ("Xe điện ngủ mơ sạc pin khách sạn sao","XE35"),("Xe chạy nước dùng phở phun sợi ở pô","XE37"),
 ("Xe cốp nối hành lang lều khách sạn","XE41"),("Xe bánh trước qua biên giới bánh sau ở lại","XE47"),
 ("Xe giao hàng đóng gói người dưới bánh","XE04"),("Xe lớn xuyên mái lều vì bị chê bé tí","XE05"),
 ("Xe say sóng tái xanh ợ bong bóng","XE22"),("Xe học đàn lập ban nhạc trong bãi","XE27"),
 ("Xe trọng lực dính giày xuống sàn quầy","XE32"),("Xe vành đai sao Thổ chạy vòng phở","XE33"),
 ("Xe thức trắng tự lau nan hoa 3 giờ sáng","XE40"),("Xe đồ chơi thiếu bữa tối cạnh bếp","XE43"),
 ("Xe đèn muỗi phát sáng bìa rừng","XE44"),("Xe biển số tỏa nhiệt đốt lửa trại","XE45"),
 ("Xe tí hon tour bên trong động cơ","XE49"),("Cả căn nhà chạy tới theo nút tìm xe","XE50"),
 ("Xe thuê theo vụ của chủ vườn rau","XE17"),("Xe gương giữ mặt trời bờ biển","XE20"),
 ("Xe in bản đồ kho báu bằng hoa lốp","XE25"),("Xe lỗ thủng bóc ra dán cửa sổ trăng","XE31"),
]
for name,code in extra_veh:
    ep = next(e for e in EPS if e[0]==code)
    add("PT","Phương tiện",f"{name} ({code})",
        f"Biến thể có chức năng mới cho «{ep[1]}», không phải bản sao đổi màu; diễn xuất cùng {ep[3]}",
        code,"Cao trào luật tập","Riêng","Tạo mới theo đề cương "+code,"phuong-tien","py")

# 4. MU/TRANG PHUC/PHU KIEN 100
tu_outfit = ["Mũ lưỡi trai xanh ngọc chỉ vàng của Tú (rig tháo rời)","Mũ bảo hiểm có mô hình xe vàng gắn trên khi Tú lái xe thật",
 "Áo khoác vàng của Tú","Áo trong trắng của Tú","Khăn xanh ngọc của Tú","Quần túi hộp xám than của Tú",
 "Giày xanh trắng của Tú","Bộ tóc đen chỏm dựng của Tú (điểm nhận diện xe tìm chủ)"]
for name in tu_outfit:
    add("MU","Mũ/trang phục/phụ kiện",name,"Nhận diện cố định của Tú mọi tập; kiểm tra không che mặt, xe trên mũ bám đúng đỉnh",
        "CHUNG","Mọi cảnh","Chung","Tạo mới theo nhận diện spec","trang-phuc","py")
costume_kinds = ["trang phục nghề/vai","phụ kiện cầm tay đặc trưng","mũ/nón nhận diện vai","trang phục biến dạng gag"]
for i,(code,title,place,obj,detail) in enumerate(EPS):
    role = ROLES[code][0]
    add("MU","Mũ/trang phục/phụ kiện",f"{costume_kinds[i%4].capitalize()} của {role.lower()} ({code})",
        f"Thiết kế riêng «{title}» tại {place}, màu tương phản áo vàng của Tú, chi tiết gợi {obj}",
        code,"Vai riêng xuất hiện","Riêng","Tạo mới theo đề cương "+code,"trang-phuc","py")
    add("MU","Mũ/trang phục/phụ kiện",f"Phụ kiện hành trình {place.lower()} cho Tú/Na/Bắp ({code})",
        f"Món đội/mang theo bối cảnh «{title}» (chống nắng/mưa/lạnh/bảo hộ tùy nơi), không thay mũ xe nhận diện trừ cảnh lái xe thật",
        code,"Hành trình","Riêng","Tạo mới; mẫu phụ kiện tham khảo bong (chỉ đọc)","trang-phuc","py")
# 8 + 100 =108 -> can dung 100: cat 8 cuoi? Giu 8 chung + 92 rieng: bo 8 muc cuoi
rows[:] = [r for r in rows if not (r["prefix"]=="MU" and int(r["ID"].split("-")[1])>100)]

# 5. DAO CU 350 = 7/tap (250 chi tieu + 100 bo sung dat moc 1609)
prop_slots = [
 ("mở màn 0–3 giây","bản xuất hiện gây chuyện lạ ngay đầu tập"),
 ("luật của tập","vật thể hiện luật, khán giả nhìn là hiểu cơ chế"),
 ("rắc rối lần một","trạng thái hỏng/phóng to sau rắc rối đầu"),
 ("rắc rối tăng cấp","trạng thái quá đà đẩy cao trào"),
 ("gỡ rối","công cụ Na/Tú dùng để gỡ theo đúng luật"),
 ("chốt hài cuối","trạng thái bất ngờ ở cú hài cuối"),
 ("cầm tay/phụ trợ cảnh","bản nhỏ cầm tay cho cận cảnh thoại"),
]
for code,title,place,obj,detail in EPS:
    for slot,desc in prop_slots:
        add("DC","Đạo cụ",f"{obj.capitalize()} — {slot} ({code})",
            f"Đạo cụ «{title}» tại {place}: {desc}; hình khối bo góc, đọc rõ ở khung dọc",
            code,slot.capitalize(),"Riêng","Tạo mới theo đề cương "+code,"dao-cu","py")

# 6. CHUYEN DONG CO THE 150 = 3/tap
body_kinds = [("phản ứng mở màn","giật mình/quay đầu về phía chuyện lạ trong 0–3 giây"),
 ("hành động rắc rối","leo/chạy/né/gỡ vật theo luật tập, tăng nhịp hai lần"),
 ("gỡ rối và chốt","thao tác gỡ đúng luật rồi đứng hình hài ở cú chốt")]
for code,title,place,obj,detail in EPS:
    for kind,desc in body_kinds:
        add("CD","Chuyển động cơ thể",f"Tú {kind} với {obj} ({code})",
            f"«{title}»: {desc}; rig tách Tú/mũ/xe, chân chạm đất đúng điểm tiếp đất, tay không xuyên đạo cụ",
            code,kind.capitalize(),"Riêng","Tạo mới; khung xương tham khảo bong/bi-video (chỉ đọc)","chuyen-dong","json")

# 7. BIEU CAM 60 = 3 nhan vat x 20
emotions = ["cười tinh nghịch","ngạc nhiên há miệng","hoảng hốt mắt tròn","quyết tâm nhíu mày","mơ màng buồn ngủ",
 "hào hứng mắt sáng","bối rối gãi đầu","tự hào ưỡn ngực","thèm ăn chảy nước miếng","sợ hãi co vai",
 "nghi ngờ nheo mắt","vui mừng nhảy cẫng","thất vọng xụ mặt","tập trung cắn môi","chóng mặt mắt xoáy",
 "lạnh run lập cập","nóng bức phẩy tay","yêu thích mắt trái tim","giận dỗi phồng má","bình thản chốt hài"]
for who,eps in [("Tú","CHUNG"),("Na","CHUNG"),("Bắp","CHUNG")]:
    for e in emotions:
        add("BCAM","Biểu cảm",f"{who} — biểu cảm {e}",
            f"Biểu cảm {e} của {who}, lông mày/miệng đồng bộ khẩu hình, dùng mọi tập; ưu tiên XE01,06,12,16,21,28,31,36,41,47 khi dựng lô mở màn",
            eps,"Mọi cảnh thoại/phản ứng","Chung","Tạo mới theo nhận diện nhân vật","bieu-cam","json")

# 8. KHAU HINH 20
visemes = ["A mở rộng","Ă/Â mở vừa","E bè môi","Ê bè hẹp","I răng lộ","O tròn nhỏ","Ô tròn vừa","Ơ mở tròn lỏng",
 "U chu môi","Ư chu lỏng","M/B/P khép môi","F/V răng chạm môi","S/X răng khít","CH/TR môi đẩy nhẹ",
 "NH lưỡi chạm vòm","NG họng mở","L đầu lưỡi lên","R rung lưỡi","Cười nói lộ răng","Ngạc nhiên O tròn lớn"]
for v in visemes:
    add("KH","Khẩu hình",f"Khẩu hình {v} (Tú/Na/Bắp dùng chung rig miệng)",
        f"Viseme tiếng Việt {v}, căn theo âm thanh thật và SRT; kiểm tra đồng bộ ở cận cảnh thoại",
        "CHUNG","Mọi cảnh thoại","Chung","Tạo mới; quy trình căn SRT tham khảo bong (chỉ đọc)","khau-hinh","json")

# 9. CHUYEN DONG PHUONG TIEN 80
veh_motions = ["đề máy rung nhẹ","tăng ga vọt lên","phanh gấp chúi đầu","rẽ trái nghiêng thân","rẽ phải nghiêng thân",
 "nhún qua ổ gà","quay bánh tại chỗ trên mũ","nhảy từ đầu này sang đầu khác","lùi xe dè dặt","đỗ xe dựng chân chống",
 "trượt bánh trên cát","bồng bềnh say sóng","bay lơ lửng trọng lực thấp","quay vòng vành đai","dừng hình gag cuối"]
for i in range(80):
    code,title,place,obj,detail = EPS[i % 50]
    m = veh_motions[i % len(veh_motions)]
    variant = ["xe trên mũ","xe thật của Tú","xe khách/đoàn"][i % 3]
    add("CDPT","Chuyển động phương tiện",f"{variant.capitalize()} {m} tại {place.lower()} ({code})",
        f"Chuyển động {m} cho {variant} trong «{title}», gắn {obj}; bánh quay đúng chiều, điểm tiếp đất không trượt",
        code,"Hành trình/gag xe","Riêng" if i>=15 else "Chung",
        "Tạo mới; nguyên lý rig xe tham khảo bi-video (chỉ đọc)","chuyen-dong-xe","json")

# 10. CAMERA 60
cam_kinds = ["toàn cảnh dọc mở màn","trung cảnh hai nhân vật thoại","cận mặt Tú phản ứng","cận xe trên mũ không che mặt",
 "góc thấp xe lao tới camera","góc cao nhìn xuống bản đồ hành trình","lia theo xe qua bối cảnh","zoom nhanh gag bất ngờ",
 "đứng yên chốt hài cuối","góc qua vai Na gỡ rối","cận tay thao tác đạo cụ luật","xoay quanh nhân vật cao trào"]
for i in range(60):
    code,title,place,obj,detail = EPS[i % 50]
    k = cam_kinds[i % len(cam_kinds)]
    add("CAM","Camera",f"Camera {k} — {place.lower()} ({code})",
        f"Preset máy quay dọc 1080×1920 cho «{title}»: {k}, giữ Tú và xe trên mũ trong khung an toàn phụ đề",
        code,"Theo phân cảnh","Riêng" if i>=12 else "Chung","Tạo mới (preset nội bộ)","camera","json")

# 11. ANH SANG 30
lights = ["bình minh vàng ấm săn mây","nắng trưa gắt chia mảng bóng","chiều tà cam ấm","đêm trăng xanh dịu",
 "đèn chợ đêm rực rỡ","ánh sáng trong nhà ấm","sương sớm khuếch tán","nắng biển chói phản chiếu gương",
 "đèn trạm vũ trụ lạnh","lửa trại nhấp nháy","đèn pha xe quét đêm","ánh sáng dưới nước san hô",
 "hoàng hôn đèo mây","đèn lễ tân khách sạn sao","nắng qua tán dừa đảo","ánh sáng gara quỹ đạo",
 "đèn bưu điện ban ngày","ánh sáng trong động cơ dầu bóng","đèn cửa khẩu tí hon","nắng quảng trường về nhà",
 "ánh sáng tiệm rửa xe bọt trắng","đèn quầy thuê xe buổi sáng","ánh sáng rừng thông cắm trại","đèn biển số lửa trại đỏ",
 "ánh sáng kho lạnh sương viên","đèn hải đăng xoay biển","ánh sáng phà biển lấp lánh","đèn lò bánh ấm nóng",
 "ánh sáng chợ nổi mặt nước","đèn quán đèo 3 giờ sáng"]
light_eps = ["XE16","XE06","XE21","XE44","XE37","XE50","XE14","XE20","XE33","XE45","XE40","XE23","XE11","XE35","XE21",
 "XE34","XE48","XE49","XE47","XE50","XE03","XE06","XE42","XE45","XE19","XE20","XE22","XE38","XE39","XE40"]
for name,code in zip(lights,light_eps):
    ep = next(e for e in EPS if e[0]==code)
    add("AS","Ánh sáng",f"Ánh sáng {name} ({code})",
        f"Preset ánh sáng điện ảnh tươi sáng cho «{ep[1]}» tại {ep[2]}, giữ màu nhận diện áo vàng/mũ xanh ngọc",
        code,"Toàn tập/cảnh chính","Riêng","Tạo mới (preset nội bộ)","anh-sang","json")

# 12. THOI TIET/MOI TRUONG 40
weather = [("nắng gắt mảng bóng phố","XE06"),("mưa riêng một ô yên xe","XE17"),("sương mù thái lát chợ cao","XE19"),
 ("gió ngược thổi diều xuống đất","XE18"),("mây săn ảnh che mặt trời","XE16"),("biển lặng đảo chạy trốn","XE21"),
 ("sóng phà làm xe say","XE22"),("tuyết mùa đông trong bãi xe","XE27"),("trọng lực thấp mặt trăng","XE31"),
 ("trọng lực nặng tiền sao Hỏa","XE32"),("vành đai sao Thổ quay vòng","XE33"),("đêm sao khách sạn vũ trụ","XE35"),
 ("mưa rào bãi xe bà che ô","XE10"),("sương đèo mất khúc cua","XE14"),("nắng bình minh mắc gương","XE20"),
 ("gió đèo Mây khóa kéo núi","XE11"),("ẩm chợ nổi tiếng động cơ nổi bóng","XE39"),("đêm rừng muỗi phát sáng","XE44"),
 ("sáng sớm đỉnh núi săn mây","XE16"),("trưa nắng đảo cát in dấu X","XE25"),("chiều thung lũng cầu treo run","XE15"),
 ("đêm lửa trại đồi cỏ","XE45"),("sáng cửa khẩu tí hon","XE47"),("mưa bọt tiệm rửa xe","XE03"),
 ("nắng sân tiệm cắt tóc","XE01"),("gió ngõ nhỏ xi nhan tai","XE02"),("bụi phố cổ giao hàng","XE04"),
 ("nắng sân nhà xe hạt đỗ","XE05"),("đêm nhà nghỉ tiếng ngáy","XE08"),("sáng bãi xe chìa khóa chọn khách","XE10"),
 ("mây ngã ba đường tắt dài","XE12"),("nắng bản núi dốc trôi","XE13"),("ẩm rạn san hô đáy biển","XE23"),
 ("nắng bãi tắm phao vịt","XE24"),("bụi trạm xăng ngày hôm qua","XE26"),("tắc đường ngã tư bản sao","XE28"),
 ("ẩm rừng cổ khủng long","XE29"),("khói xưởng máy phố xưa","XE30"),("đêm quán đèo cà phê thức trắng","XE40"),
 ("sáng quảng trường nút tìm xe","XE50")]
for name,code in weather:
    ep = next(e for e in EPS if e[0]==code)
    add("TT","Thời tiết/môi trường",f"Môi trường {name} ({code})",
        f"Hệ hạt/trạng thái môi trường cho «{ep[1]}»: {name}, tương tác trực tiếp với {ep[3]}",
        code,"Toàn cảnh/cảnh luật","Riêng","Tạo mới; hệ hạt tham khảo xalo2097 (chỉ đọc nguồn)","thoi-tiet","json")

# 13. VFX 150 = 3/tap
vfx_kinds = [("hiệu ứng luật kích hoạt","tia sáng/vệt chuyển động khi luật tập bắt đầu tác động"),
 ("hiệu ứng rắc rối tăng cấp","phóng to/nhân bản/rung lắc đẩy cao trào"),
 ("hiệu ứng chốt hài","bùng nổ nhỏ/trái tim/sao quay quanh cú hài cuối")]
for code,title,place,obj,detail in EPS:
    for kind,desc in vfx_kinds:
        add("VFX","VFX",f"VFX {kind} quanh {obj} ({code})",
            f"«{title}»: {desc}; phong cách blocky tươi sáng, không che mặt Tú/phụ đề",
            code,kind.capitalize(),"Riêng","Kế thừa kỹ thuật VFX xalo2097 (chỉ đọc nguồn, sao chép sang) + tạo mới theo tập","vfx","json")

# 14. SFX 200 = 4/tap
sfx_kinds = [("tiếng mở màn chuyện lạ","âm thanh gây tò mò 0–3 giây"),("tiếng luật kích hoạt","âm thanh đặc trưng cơ chế luật"),
 ("tiếng rắc rối leo thang","âm thanh tăng nhịp khi rắc rối nhân lên"),("tiếng chốt hài","âm thanh bất ngờ khép tập")]
for code,title,place,obj,detail in EPS:
    for kind,desc in sfx_kinds:
        add("SFX","SFX",f"SFX {kind} — {obj} ({code})",
            f"«{title}»: {desc} gắn {obj}; tổng âm lượng tập mục tiêu −14 LUFS",
            code,kind.capitalize(),"Riêng","Kế thừa SFX xalo2097 (chỉ đọc nguồn, sao chép sang) + tổng hợp mới",
            "sfx","wav","Kế thừa xalo2097: kiểm tra giấy phép nguồn trước khi xuất bản; bản tổng hợp mới là nội bộ")

# 15. NHAC NEN 60
music_moods = ["vui nhộn mở màn","hành trình phượt nhẹ","gỡ rối thông minh","cao trào rắc rối","ấm áp về nhà","kỳ ảo phép thuật"]
for i in range(60):
    code,title,place,obj,detail = EPS[i % 50]
    mood = music_moods[i % len(music_moods)]
    add("NHAC","Nhạc nền",f"Nhạc nền {mood} — {place.lower()} ({code})",
        f"Vòng nhạc nền {mood} cho «{title}», không lấn thoại Việt, cắt loop theo thời lượng âm thanh thật 150–175 giây",
        code,"Toàn tập","Riêng" if i>=10 else "Chung","Kế thừa nhạc xalo2097 (chỉ đọc nguồn, sao chép sang) + sáng tác/tổng hợp mới",
        "nhac-nen","wav","Kế thừa xalo2097: kiểm tra giấy phép nguồn trước khi xuất bản; bản mới là nội bộ")

# 16. NHAC CHUYEN 30
trans = ["mở đầu logo mũ xe","chuyển cảnh rắc rối một","chuyển cảnh rắc rối hai","sting ngạc nhiên","sting gỡ rối thành công",
 "kết tập chốt hài","chuyển ngày mới","chuyển địa điểm hành trình","sting xe trên mũ phóng đi","sting bản sao xuất hiện"]
for i in range(30):
    code,title,place,obj,detail = EPS[(i*7) % 50]
    t = trans[i % len(trans)]
    add("NCH","Nhạc chuyển",f"Nhạc chuyển {t} — {obj} ({code})",
        f"Đoạn nhạc ngắn {t} dùng trong «{title}», khớp nhịp cắt cảnh và SFX luật",
        code,"Chuyển cảnh/mở/kết","Riêng" if i>=10 else "Chung","Kế thừa nhạc chuyển xalo2097 (chỉ đọc nguồn) + tổng hợp mới",
        "nhac-chuyen","wav","Kế thừa xalo2097: kiểm tra giấy phép nguồn trước khi xuất bản; bản mới là nội bộ")

# 17. GIONG TTS 25 (ke thua 25 giong xalo2097)
voice_roles = ["Tú chính — nam trẻ tinh nghịch","Na — nữ nhanh nhẹn gỡ rối","Bắp — nam mê ăn hài",
 "Người kể chuyện ấm áp","Bà cụ hiền hậu","Ông chủ tiệm trầm","Cô bán hàng tươi","Shipper nhanh miệng",
 "Thợ máy khàn nhẹ","Thuyền trưởng vang","Cán bộ nghiêm mà hài","Đầu bếp hào sảng","Lễ tân lịch sự",
 "Khách sao Hỏa lạ tai","GPS háu ăn điện tử","Vẹt bắt chước the thé","Khủng long mẹ trầm ấm",
 "Mây nhiếp ảnh bay bổng","Cua giữ xe lách cách","Muỗi đầu đàn vo ve","Mẹ Tú dịu dàng",
 "Bác dẫn đường điềm đạm","Em nhỏ trong trẻo","Quản trò lửa trại sôi nổi","Nhân viên bưu điện rõ chữ"]
for v in voice_roles:
    add("TTS","Giọng TTS",f"Giọng TTS {v}",
        "Hồ sơ giọng Việt tự nhiên, đo thời lượng theo âm thanh thật, căn khẩu hình + SRT; ưu tiên 10 tập mở màn XE01,06,12,16,21,28,31,36,41,47",
        "CHUNG","Thoại/kể mọi tập","Chung","Kế thừa 25 giọng xalo2097 (VieNeu-TTS, chỉ đọc nguồn, sao chép sang)",
        "giong-tts","json","VieNeu-TTS Apache-2.0: ghi credit + nhãn nội dung tổng hợp khi xuất bản")

# ---- kiem tra ----
counts = Counter(r["Loại"] for r in rows)
expected = {"Nhân vật":74,"Bối cảnh":100,"Phương tiện":80,"Mũ/trang phục/phụ kiện":100,"Đạo cụ":350,
 "Chuyển động cơ thể":150,"Biểu cảm":60,"Khẩu hình":20,"Chuyển động phương tiện":80,"Camera":60,
 "Ánh sáng":30,"Thời tiết/môi trường":40,"VFX":150,"SFX":200,"Nhạc nền":60,"Nhạc chuyển":30,"Giọng TTS":25}
assert dict(counts)==expected, (dict(counts), expected)
assert len(rows)==1609, len(rows)
assert len({r["ID"] for r in rows})==1609
assert len({r["Tên tài sản"] for r in rows})==1609
assert all(r["Trạng thái"]=="QUEUED" and r["Phiên bản"]=="v1" and r["QA"]=="" for r in rows)

COLS = ["ID","Loại","Tên tài sản","Mô tả cụ thể","Tập sử dụng","Cảnh/giai đoạn","Dùng chung/riêng",
        "Ưu tiên","Nguồn","Giấy phép","Đường dẫn dự kiến","Phiên bản","Trạng thái","QA","Ghi chú"]

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT,"asset-matrix.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
    for r in rows: w.writerow({c:r[c] for c in COLS})

wb = Workbook()
hdr_fill = PatternFill("solid", fgColor="0E7C86"); hdr_font = Font(bold=True, color="FFFFFF")
def write_sheet(ws, data):
    ws.append(COLS)
    for c in ws[1]: c.fill=hdr_fill; c.font=hdr_font; c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
    for r in data: ws.append([r[c] for c in COLS])
    widths=[12,20,52,62,12,24,14,18,44,40,52,10,12,10,14]
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(vertical="top",wrap_text=True)

ws = wb.active; ws.title="TongHop"
ws.append(["ASSET-MATRIX — Xe Cộ Hoạt Hình (XE01–XE50)"]); ws["A1"].font=Font(bold=True,size=16,color="0E7C86")
ws.append(["Nhân vật chính: Tú — mũ lưỡi trai xanh ngọc chỉ vàng, xe tay ga vàng kem trên đỉnh mũ (không che mặt), áo khoác vàng, khăn xanh ngọc."])
ws.append(["10 tập mở màn ưu tiên: XE01, XE06, XE12, XE16, XE21, XE28, XE31, XE36, XE41, XE47 — cột Ưu tiên ghi 'Mở màn (ưu tiên)' / 'Chung toàn series'."])
ws.append(["LƯU Ý SỐ HỌC: cộng 17 chỉ tiêu lẻ trong lệnh = 1.509, thấp hơn mốc tối thiểu 1.609 đúng 100. Đã bổ sung 100 đạo cụ (Đạo cụ 350 thay vì 250) để tổng = 1.609, mọi chỉ tiêu lẻ còn lại giữ nguyên."])
ws.append(["Trạng thái toàn bộ: QUEUED, phiên bản v1, QA trống (chưa chấm). Không PASS khi chưa kiểm thật; QA tài sản ≥7/10, Tú mục tiêu 9/10."])
ws.append([]); ws.append(["Loại tài sản","Chỉ tiêu lệnh","Số lượng trong matrix","Tiền tố ID","Sheet"])
prefix_of = {}
for r in rows: prefix_of[r["Loại"]]=r["prefix"]
quota = dict(expected); quota["Đạo cụ"]=250
for loai in expected:
    ws.append([loai, quota[loai], counts[loai], prefix_of[loai]+"-###", loai.replace("/","-")[:31]])
ws.append(["TỔNG",1509,len(rows),"",""])
for c in ws[7]: c.fill=hdr_fill; c.font=hdr_font
for row in ws.iter_rows(min_row=8):
    for c in row: c.font=Font(bold=(c.row==8+len(expected)))
for col,w in zip("ABCDE",[34,16,24,16,34]): ws.column_dimensions[col].width=w
ws.merge_cells("A1:E1"); ws.merge_cells("A2:E2"); ws.merge_cells("A3:E3"); ws.merge_cells("A4:E4"); ws.merge_cells("A5:E5")
for r in range(2,6): ws.cell(row=r,column=1).alignment=Alignment(wrap_text=True,vertical="top"); ws.row_dimensions[r].height=30

for loai in expected:
    write_sheet(wb.create_sheet(loai.replace("/","-")[:31]), [r for r in rows if r["Loại"]==loai])
write_sheet(wb.create_sheet("TatCa"), rows)
wb.save(os.path.join(OUT,"ASSET-MATRIX.xlsx"))
print("TOTAL",len(rows))
for k in expected: print(k, counts[k])
print("priority rows:", sum(1 for r in rows if r["Ưu tiên"]=="Mở màn (ưu tiên)"))
