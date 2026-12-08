# Builds a self-authored Vietnamese quote .docx in Arial with three pictures
# (colour PNG, PNG with alpha, JPEG) for the upstream PR measurements.
import sys, io
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image, ImageDraw

out = sys.argv[1]
work = sys.argv[2]

def logo_rgb(path):
    im = Image.new('RGB', (240, 80), (250, 250, 250))
    d = ImageDraw.Draw(im)
    for x in range(0, 240, 20):
        d.rectangle([x, 0, x + 9, 79], fill=(200, 40, 40))
    d.ellipse([90, 10, 150, 70], fill=(30, 90, 200))
    im.save(path)

def logo_alpha(path):
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, 150, 150], fill=(20, 150, 80, 255))
    d.rectangle([60, 60, 100, 100], fill=(255, 200, 0, 128))
    im.save(path)

def photo_jpeg(path):
    im = Image.new('RGB', (300, 200))
    px = im.load()
    for y in range(200):
        for x in range(300):
            px[x, y] = (x * 255 // 299, y * 255 // 199, 160)
    im.save(path, quality=90)

a, b, c = work + '/logo_rgb.png', work + '/logo_alpha.png', work + '/photo.jpg'
logo_rgb(a); logo_alpha(b); photo_jpeg(c)

d = Document()
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(11)
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2)

p = d.add_paragraph()
p.add_run().add_picture(a, width=Cm(4))
p.add_run('   ')
p.add_run().add_picture(b, width=Cm(2))
p.add_run('   ')
p.add_run().add_picture(c, width=Cm(3))

t = d.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('BÁO GIÁ'); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0xC0, 0x1E, 0x1E)
d.add_paragraph('Kính gửi: Cửa hàng Ánh Dương — Đường Hùng Vương, phường Bến Thành, Thành phố Hồ Chí Minh')
p = d.add_paragraph('Số: '); p.add_run('BG-0142').bold = True; p.add_run(' · Ngày 08/12 · Hiệu lực mười lăm ngày')
d.add_paragraph('Chúng tôi xin gửi quý khách bảng giá các mặt hàng dưới đây. Giá đã bao gồm thuế giá trị gia tăng, '
                'chưa gồm phí vận chuyển ngoài nội thành; hàng được giao trong giờ hành chính từ thứ Hai đến thứ Bảy.')

rows = [('STT', 'Tên hàng', 'ĐVT', 'SL', 'Đơn giá', 'Thành tiền'),
        ('1', 'Dầu nhớt tổng hợp thùng bốn lít', 'thùng', '10', '850.000', '8.500.000'),
        ('2', 'Lọc gió điều hoà loại tốt', 'cái', '5', '420.000', '2.100.000'),
        ('3', 'Nước làm mát động cơ (hàng tặng)', 'chai', '2', '0', '0')]
tb = d.add_table(rows=len(rows) + 1, cols=6); tb.style = 'Table Grid'
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        cell = tb.cell(i, j); cell.text = v
        if i == 0: cell.paragraphs[0].runs[0].bold = True
        if j >= 3 and i > 0: cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
m = tb.cell(4, 0).merge(tb.cell(4, 4)); m.text = 'TỔNG CỘNG'; m.paragraphs[0].runs[0].bold = True
tb.cell(4, 5).text = '10.600.000'; tb.cell(4, 5).paragraphs[0].runs[0].bold = True

p = d.add_paragraph(); p.add_run('Bằng chữ: ').bold = True
p.add_run('Mười triệu sáu trăm nghìn đồng.').italic = True
for s in ['Giao hàng trong ba ngày làm việc kể từ khi xác nhận đơn.',
          'Thanh toán chuyển khoản toàn bộ khi nhận hàng.',
          'Đổi trả trong bảy ngày nếu hàng lỗi do nhà sản xuất.']:
    d.add_paragraph(s, style='List Number')
d.save(out)
print('wrote', out)
