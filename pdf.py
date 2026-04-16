from fpdf import FPDF
import os

class PDF(FPDF):
    def header(self):
        # Header background (Dark Gray)
        self.set_fill_color(50, 50, 50)
        self.rect(0, 0, 210, 30, 'F')

        # Header Text (White)
        self.set_text_color(255, 255, 255)
        self.set_font('Helvetica', 'B', 18)
        self.cell(0, 10, "Rushikesh Kakasaheb Pharate", ln=True, align='C')
        self.set_font('Helvetica', '', 12)
        self.cell(0, 8, "Cybersecurity Trainee | Network & Security Enthusiast", ln=True, align='C')
        self.set_font('Helvetica', '', 10)
        self.cell(0, 8, "📞 9209420049   ✉ rushipharate07@gmail.com   🔗 linkedin.com/in/rushikesh-pharate-46ab63346", ln=True, align='C')
        self.ln(5)

# Create PDF instance
pdf = PDF()
pdf.add_page()
pdf.set_auto_page_break(auto=True, margin=10)

# Layout coordinates
left_x = 10
right_x = 75
line_height = 6

# Text color for content
pdf.set_text_color(50, 50, 50)

# Function for section headings
def section_title(title):
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 8, title, ln=True)
    pdf.set_font('Helvetica', '', 10)

# ----- LEFT COLUMN -----
pdf.set_xy(left_x, 40)

# Education
section_title("Education")
pdf.multi_cell(60, line_height, """BBA (Computer Applications)
Shri Vasantrao Pharate Patil College, Pune
2023–Present | 2nd Year, 4th Sem | SGPA: 76.67%

HSC – Commerce (IT Specialization) | 2022
SSC – General | 2020""")

pdf.ln(2)
section_title("Technical Skills")
pdf.multi_cell(60, line_height, """• Networking & Security
• IP Addressing, VLANs, Routing & Switching
• Firewalls, VPNs, EIGRP, OSPF
• Vulnerability Assessment, SIEM Basics
• ISO 27001, NIST, GDPR (Basics)
• Endpoint & Access Control""")

pdf.ln(2)
section_title("Tools")
pdf.multi_cell(60, line_height, """Nmap
Wireshark
Burp Suite (Basic)
Cisco Packet Tracer
Kali Linux (Basic)""")

pdf.ln(2)
section_title("Certifications")
pdf.multi_cell(60, line_height, """CCNA Training (Ongoing)
Cybersecurity Basics""")

# ----- RIGHT COLUMN -----
pdf.set_xy(right_x, 40)

section_title("Career Objective")
pdf.multi_cell(120, line_height, """Enthusiastic BBA (CA) student with foundational knowledge in Networking and Cybersecurity. Skilled in auditing, vulnerability assessment, and secure configurations. Seeking hands-on experience in IT security to strengthen technical expertise.""")

pdf.ln(2)
section_title("Projects & Practical Work")
pdf.multi_cell(120, line_height, """• Network Scanner Application – Built GUI + Web tool to detect hosts and open ports; practiced auditing concepts.
• Cybersecurity & Networking Labs – Performed scanning and traffic analysis using Nmap & Wireshark; configured VLANs and routing.
• System Auditing Practice – Identified misconfigurations, compliance gaps, and documented audit findings.""")

pdf.ln(2)
section_title("Achievements")
pdf.multi_cell(120, line_height, """• Completed practical networking and cybersecurity exercises.
• Built foundational skills in security auditing and network defense.
• Continuously learning SOC operations and ethical hacking basics.""")

pdf.ln(2)
section_title("Declaration")
pdf.multi_cell(120, line_height, """I hereby declare that the above information is true and correct to the best of my knowledge.
Rushikesh K. Pharate | Pune, Maharashtra | November 2025""")

# Save PDF
output_filename = "Rushikesh_Pharate_Cybersecurity_Resume_Corporate.pdf"
pdf.output(output_filename)
print(f"✅ Resume created successfully: {output_filename}")

# Optional: Open automatically (Windows only)
try:
    os.startfile(output_filename)
except:
    pass
