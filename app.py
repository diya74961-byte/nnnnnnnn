import streamlit as st
import hashlib
import datetime
import io
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image

# Register Algerian font if available, else fallback
try:
    pdfmetrics.registerFont(TTFont('Algerian', 'Algerian.ttf'))
    FONT_NAME = "Algerian"
except:
    FONT_NAME = "Helvetica-Bold"

# Blockchain setup
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        value = str(self.index) + str(self.timestamp) + str(self.data) + str(self.previous_hash)
        return hashlib.sha256(value.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), "Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_data):
        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), new_data, latest_block.hash)
        self.chain.append(new_block)
        return new_block

blockchain = Blockchain()

# Generate PDF Certificate
def generate_pdf_certificate(student_name, uid, course, date, cert_id):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Add Logo if available
    try:
        logo = ImageReader("Screenshot 2025-06-30 132830.png")
        c.drawImage(logo, 50, height - 150, width=120, height=100)
    except:
        pass

    # Certificate Heading
    c.setFont(FONT_NAME, 28)
    c.drawCentredString(width/2, height - 100, "Certificate of Completion")

    # Student Details
    c.setFont("Helvetica", 14)
    c.drawString(100, height - 200, f"Name: {student_name}")
    c.drawString(100, height - 230, f"UID: {uid}")
    c.drawString(100, height - 260, f"Course: {course}")
    c.drawString(100, height - 290, f"Date: {date}")
    c.drawString(100, height - 320, f"Certificate ID: {cert_id}")

    # Generate QR Code
    qr = qrcode.make(f"Certificate ID: {cert_id}\nName: {student_name}\nUID: {uid}\nCourse: {course}\nDate: {date}")
    qr_bytes = io.BytesIO()
    qr.save(qr_bytes, format="PNG")
    qr_bytes.seek(0)
    qr_img = ImageReader(qr_bytes)
    c.drawImage(qr_img, width - 200, height - 250, width=120, height=120)

    c.showPage()
    c.save()

    buffer.seek(0)
    return buffer

# Streamlit UI
st.title("🎓 Blockchain-based Certificate Verification")

menu = ["Issue Certificate", "View Blockchain"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Issue Certificate":
    st.subheader("Issue a New Certificate")

    name = st.text_input("Enter Student Name")
    uid = st.text_input("Enter Student UID (Mandatory)")
    course = st.text_input("Enter Course Name")
    date = st.date_input("Date of Issue", datetime.date.today())

    if st.button("Generate Certificate"):
        if not uid:
            st.error("UID is mandatory. Please enter UID.")
        else:
            cert_id = hashlib.sha256(f"{name}{uid}{course}{date}".encode()).hexdigest()[:10]
            data = {"name": name, "uid": uid, "course": course, "date": str(date), "cert_id": cert_id}
            blockchain.add_block(data)

            st.success("✅ Certificate Issued & Stored on Blockchain")

            pdf_file = generate_pdf_certificate(name, uid, course, date, cert_id)
            st.download_button("⬇️ Download Certificate (PDF)", pdf_file, file_name=f"{name}_certificate.pdf")

elif choice == "View Blockchain":
    st.subheader("Blockchain Ledger")
    for block in blockchain.chain:
        st.write(f"**Index:** {block.index}")
        st.write(f"**Timestamp:** {block.timestamp}")
        st.write(f"**Data:** {block.data}")
        st.write(f"**Hash:** {block.hash}")
        st.write(f"**Previous Hash:** {block.previous_hash}")
        st.markdown("---")
