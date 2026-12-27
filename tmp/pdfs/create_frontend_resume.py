from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

for name, filename in [('Arial','arial.ttf'), ('Arial-Bold','arialbd.ttf'), ('Arial-Italic','ariali.ttf')]:
    pdfmetrics.registerFont(TTFont(name, 'C:/Windows/Fonts/' + filename))
pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='Arial-Bold', italic='Arial-Italic')
out = 'output/pdf/Shivarajgouda_React_Frontend_Developer_Resume.pdf'
c = canvas.Canvas(out, pagesize=A4)
c.setTitle('Shivarajgouda Piddanagoudra | React Frontend Developer')
c.setAuthor('Shivarajgouda Piddanagoudra')
W,H = A4
ink = colors.HexColor('#20282c')
slate = colors.HexColor('#404d54')
muted = colors.HexColor('#47545b')
rule = colors.HexColor('#b8c0c3')
white = colors.white
left, right = 43, W-43
body = ParagraphStyle('body', fontName='Arial', fontSize=10.2, leading=13.5, textColor=ink)
small = ParagraphStyle('small', parent=body, fontSize=9.5, leading=14, textColor=muted)
bullet_style = ParagraphStyle('bullet', parent=body, leftIndent=14, firstLineIndent=0, bulletIndent=1)

def para(t,y,style=None,x=None,w=None):
    style = body if style is None else style
    x = left if x is None else x
    w = right-x if w is None else w
    p=Paragraph(t,style)
    _,h=p.wrap(w,800)
    p.drawOn(c,x,y-h)
    return y-h

def section(t,y):
    c.setFillColor(ink); c.setFont('Arial-Bold',11)
    c.drawString(left,y-11,t.upper())
    c.setStrokeColor(rule); c.setLineWidth(.65)
    c.line(left,y-17,right,y-17)
    return y-26

def entry(title,meta,y):
    y=para('<b>'+escape(title)+'</b>',y)
    y=para(escape(meta),y-2,small)
    return y-5

def bullets(items,y):
    for item in items:
        p=Paragraph(item,bullet_style,bulletText='•')
        _,h=p.wrap(right-left,800)
        p.drawOn(c,left,y-h)
        y-=h+3
    return y

def link(text,url,x,y):
    c.setFont('Arial',9.5); c.setFillColor(white)
    c.drawString(x,y,text)
    width=pdfmetrics.stringWidth(text,'Arial',9.5)
    c.linkURL(url,(x,y-2,x+width,y+10),relative=0,thickness=0)
    return x+width

def header():
    c.setFillColor(slate); c.rect(29,H-151,W-58,127,fill=1,stroke=0)
    c.setFillColor(white); c.setFont('Arial-Bold',22)
    c.drawString(43,H-54,'SHIVARAJGOUDA PIDDANAGOUDRA')
    c.setFont('Arial',11)
    c.drawString(43,H-74,'React.js Frontend Developer | JavaScript | HTML5 | CSS3')
    c.setFont('Arial',9.5)
    c.drawString(43,H-94,'Bengaluru, Karnataka | +91 7829133936')
    link('shivarajgoudapiddanagoudra@gmail.com','mailto:shivarajgoudapiddanagoudra@gmail.com',43,H-109)
    x=43
    for label,url in [('LinkedIn','https://www.linkedin.com/in/shivarajgouda-piddanagoudra/'),('GitHub','https://github.com/ShivaRaj-121/'),('Portfolio','https://shivaraj-portfolio.shivarajgoudapiddanagoudra.workers.dev/')]:
        x=link(label,url,x,H-134)+16
    c.setFillColor(white); c.linkURL('tel:+917829133936',(43,H-97,240,H-82),thickness=0)

def footer(n):
    c.setStrokeColor(rule); c.line(left,39,right,39)
    c.setFillColor(muted); c.setFont('Arial',8)
    c.drawString(left,25,'Shivarajgouda Piddanagoudra | React.js Frontend Developer')
    c.drawRightString(right,25,str(n)+' / 2')

header()
y=H-166
y=section('Professional summary',y)
y=para('React.js frontend developer with a BCA (CGPA 8.73) and six months of full-stack training. Builds responsive, role-based interfaces using React.js, JavaScript, HTML5 and CSS3. Experienced in integrating REST APIs with forms, dashboards and data-driven views. Django REST Framework and MySQL experience supports collaboration across the frontend and backend.',y)-13
y=section('Technical skills',y)
for s in [
    '<b>Frontend</b>  |  React.js, JavaScript, HTML5, CSS3, Bootstrap, Tailwind CSS',
    '<b>Interface development</b>  |  Responsive layouts, reusable components, role-based dashboards, navigation and transitions',
    '<b>Integration</b>  |  REST APIs, JSON, CRUD workflows, Postman',
    '<b>Backend &amp; tools</b>  |  Python, Django, DRF, MySQL, Git, GitHub, VS Code',
    '<b>Foundations</b>  |  OOP, DBMS, operating systems, computer networks']:
    y=para(s,y)-3
y-=10
y=section('Training & experience',y)
y=entry('Python Full Stack Development Intern & Training Program','Pentagon Space Pvt. Ltd., Bengaluru | Nov 2025 - May 2026',y)
y=bullets([
    'Built React.js interfaces for healthcare and movie booking applications, connecting screens to Django REST Framework endpoints.',
    'Integrated authentication, validation and CRUD workflows with frontend forms and data views.',
    'Used Git and GitHub for version control and Postman to test API responses during development.'
],y)-5
y=entry('Python Programming Intern','YBI Foundation (Virtual) | Oct 2024 - Nov 2024',y)
y=bullets(['Developed and debugged Python programs using OOP, file handling and exception handling.'],y)-10
y=section('Selected project',y)
y=entry('Heaven PG Management','React.js, JavaScript, CSS, Django REST Framework, MySQL',y)
y=bullets([
    'Developed a responsive frontend for managing paying guest accommodation across desktop and mobile screens.',
    'Designed role-based dashboards for PG owners, managers, cooks and residents, with views for rooms, rent ledgers, food menus and announcements.',
    'Implemented mobile-friendly navigation, smooth page transitions and a consistent visual layout across role-specific screens.',
    'Integrated REST APIs to display room details, rent records, food menus and announcements from the application database.'
],y)
assert y>47, y
footer(1); c.showPage()

body = ParagraphStyle('body2', parent=body, fontSize=10.2, leading=15)
small = ParagraphStyle('small2', parent=small, leading=14)
bullet_style = ParagraphStyle('bullet2', parent=bullet_style, fontSize=10.2, leading=15)
c.setFillColor(slate); c.rect(29,H-83,W-58,59,fill=1,stroke=0)
c.setFillColor(white); c.setFont('Arial-Bold',15)
c.drawString(left,H-48,'SHIVARAJGOUDA PIDDANAGOUDRA')
c.setFont('Arial',9.5); c.drawString(left,H-65,'React.js Frontend Developer | Projects & education')
y=H-101
y=section('Additional projects',y)
y=entry('PrintDrop - Secure Print Job Submission Platform','React.js, Django REST Framework, JWT | 2026',y)
y=bullets([
    'Built a React.js interface for a QR-based print submission workflow, connecting file uploads to Django REST endpoints.',
    'Supported a 20 MB per-file limit and up to 15 uploads per session, with backend session expiry and authenticated shop APIs.'
],y)-6
y=entry('AI Health Prediction Patient Management System','React.js, JavaScript, HTML5, CSS3, Bootstrap, DRF, MySQL, Gemini AI | 2026',y)
y=bullets([
    'Built responsive React.js screens for patient registration and medical records using HTML5, CSS3 and Bootstrap.',
    'Connected frontend views to REST APIs for authentication, patient records and prediction workflows, including Gemini AI recommendations.'
],y)-6
y=entry('Movie Ticket Booking Web Application','JavaScript, HTML5, CSS3, Bootstrap, Django, MySQL | 2026',y)
y=bullets([
    'Developed responsive user and admin interfaces for movie bookings, seat selection and booking history.',
    'Connected booking screens to live seat availability and authentication workflows backed by Django.'
],y)-6
y=entry('Personal Portfolio Website','React.js, HTML5, CSS3, Tailwind CSS | 2026',y)
y=bullets(['Built and publicly deployed a responsive single-page portfolio using reusable React components.'],y)-8
y=section('Education',y)
y=entry('Bachelor of Computer Applications (BCA)',"SME's Abdul Kalam BCA College, Gadag | Aug 2022 - Jul 2025",y)
y=para('<b>CGPA 8.73</b> | Coursework included Software Engineering, OOP, DBMS, Web Development, Operating Systems and Computer Networks.',y)-9
y=section('Certifications',y)
y=para('Python Full Stack Development - Pentagon Space, Bengaluru<br/>Python Programming Internship - YBI Foundation',y)
assert y>47, y
footer(2); c.showPage(); c.save()
