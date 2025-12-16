"""Invoice generation and printing module"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                 Paragraph, Spacer)
from reportlab.lib.enums import TA_CENTER
from datetime import datetime
import os


class InvoiceGenerator:
    """Generate professional invoices for billing"""

    def __init__(self, db, export_dir="exports"):
        """Initialize invoice generator"""
        self.db = db
        self.invoice_dir = export_dir
        self.create_invoice_directory()

    def create_invoice_directory(self):
        """Create invoices directory if it doesn't exist"""
        if not os.path.exists(self.invoice_dir):
            os.makedirs(self.invoice_dir)

    def generate_invoice_pdf(self, bill_id, output_filename=None):
        """Generate PDF invoice for a bill"""
        try:
            # Get bill details
            bill = self.db.get_bill_details(bill_id)
            if not bill:
                return False, "Bill not found"

            # Set output filename
            if output_filename is None:
                ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_filename = f"Invoice_{bill_id}_{ts}.pdf"

            filepath = os.path.join(self.invoice_dir, output_filename)

            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=letter,
                                   rightMargin=0.5*inch,
                                   leftMargin=0.5*inch,
                                   topMargin=0.75*inch,
                                   bottomMargin=0.75*inch)

            # Container for elements
            elements = []
            styles = getSampleStyleSheet()

            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor("#2196F3"),
                spaceAfter=6,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            elements.append(Paragraph("🏥 HOSPITAL INVOICE", title_style))
            elements.append(Spacer(1, 0.2*inch))

            # Hospital info
            hospital_style = ParagraphStyle(
                'HospitalInfo',
                parent=styles['Normal'],
                fontSize=10,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#333")
            )
            elements.append(Paragraph(
                "Advanced Hospital Management System", hospital_style))
            elements.append(Paragraph(
                "Professional Healthcare Services", hospital_style))
            elements.append(Spacer(1, 0.2*inch))

            # Invoice header information
            header_data = [
                ["Invoice Number:", f"INV-{bill[0]:05d}", "Invoice Date:",
                 bill[11].split(' ')[0] if bill[11] else "N/A"],
                ["Patient:", bill[12], "Patient Phone:",
                 bill[13] if bill[13] else "N/A"],
                ["Doctor:", bill[14], "Specialization:",
                 bill[15] if bill[15] else "N/A"],
                ["Payment Status:", bill[9], "Payment Method:",
                 bill[10] if bill[10] else "Not Specified"]
            ]

            header_table = Table(header_data,
                               colWidths=[1.5*inch, 1.5*inch, 1.5*inch,
                                         1.5*inch])
            header_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1),
                 colors.HexColor("#E3F2FD")),
                ('BACKGROUND', (2, 0), (2, -1),
                 colors.HexColor("#E3F2FD")),
                ('TEXTCOLOR', (0, 0), (-1, -1),
                 colors.HexColor("#333")),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1,
                 colors.HexColor("#BDBDBD")),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(header_table)
            elements.append(Spacer(1, 0.2*inch))

            # Billing details table
            billing_data = [
                ["Description", "Amount"]
            ]

            # Consultation fee
            billing_data.append(["Consultation Fee", f"UGX {bill[5]:,.0f}"])

            # Medicine cost
            if bill[6] > 0:
                billing_data.append(["Medicine Cost", f"UGX {bill[6]:,.0f}"])

            # Test cost
            if bill[7] > 0:
                billing_data.append(["Test Cost", f"UGX {bill[7]:,.0f}"])

            # Other charges
            if bill[8] > 0:
                billing_data.append(["Other Charges", f"UGX {bill[8]:,.0f}"])

            # Total
            billing_data.append(["", ""])  # Spacer row
            billing_data.append(["TOTAL AMOUNT", f"UGX {bill[8]:,.0f}"])

            billing_table = Table(billing_data,
                                 colWidths=[4*inch, 2*inch])
            billing_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0),
                 colors.HexColor("#2196F3")),
                ('TEXTCOLOR', (0, 0), (-1, 0),
                 colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, -1), (-1, -1),
                 colors.HexColor("#4CAF50")),
                ('TEXTCOLOR', (0, -1), (-1, -1),
                 colors.whitesmoke),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, -1), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1,
                 colors.HexColor("#BDBDBD")),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -2),
                 [colors.white, colors.HexColor("#F5F5F5")]),
            ]))
            elements.append(billing_table)
            elements.append(Spacer(1, 0.3*inch))

            # Footer
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=9,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#666")
            )
            elements.append(Paragraph(
                "Thank you for choosing our hospital. For any inquiries, "
                "please contact us.",
                footer_style
            ))
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph(
                f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                footer_style
            ))

            # Build PDF
            doc.build(elements)
            return True, filepath

        except Exception as e:
            return False, f"Error generating invoice: {str(e)}"

    def generate_invoice_html(self, bill_id, output_filename=None):
        """Generate HTML invoice for a bill"""
        try:
            # Get bill details
            bill = self.db.get_bill_details(bill_id)
            if not bill:
                return False, "Bill not found"

            # Set output filename
            if output_filename is None:
                ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_filename = f"Invoice_{bill_id}_{ts}.html"

            filepath = os.path.join(self.invoice_dir, output_filename)

            # Create HTML content
            html_content = f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Invoice - Bill #{bill[0]}</title>
                <style>
                    * {{
                        margin: 0;
                        padding: 0;
                        box-sizing: border-box;
                    }}

                    body {{
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        background-color: #f5f5f5;
                        padding: 20px;
                    }}

                    .container {{
                        max-width: 800px;
                        margin: 0 auto;
                        background-color: white;
                        padding: 40px;
                        border-radius: 8px;
                        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    }}

                    .header {{
                        text-align: center;
                        border-bottom: 3px solid #2196F3;
                        padding-bottom: 20px;
                        margin-bottom: 30px;
                    }}

                    .header h1 {{
                        color: #2196F3;
                        font-size: 28px;
                        margin-bottom: 5px;
                    }}

                    .header p {{
                        color: #666;
                        font-size: 13px;
                    }}

                    .invoice-info {{
                        display: grid;
                        grid-template-columns: 1fr 1fr;
                        gap: 20px;
                        margin-bottom: 30px;
                    }}

                    .info-box {{
                        background-color: #f9f9f9;
                        padding: 15px;
                        border-left: 4px solid #2196F3;
                    }}

                    .info-box strong {{
                        color: #333;
                        display: block;
                        margin-bottom: 3px;
                    }}

                    .info-box span {{
                        color: #666;
                        font-size: 14px;
                    }}

                    table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin: 30px 0;
                    }}

                    table thead {{
                        background-color: #2196F3;
                        color: white;
                    }}

                    table th {{
                        padding: 12px;
                        text-align: left;
                        font-weight: bold;
                    }}

                    table td {{
                        padding: 12px;
                        border-bottom: 1px solid #ddd;
                    }}

                    table tbody tr:nth-child(odd) {{
                        background-color: #f9f9f9;
                    }}

                    .total-row {{
                        background-color: #4CAF50 !important;
                        color: white;
                        font-weight: bold;
                        font-size: 16px;
                    }}

                    .amount {{
                        text-align: right;
                    }}

                    .footer {{
                        text-align: center;
                        color: #666;
                        font-size: 12px;
                        margin-top: 40px;
                        padding-top: 20px;
                        border-top: 1px solid #ddd;
                    }}

                    @media print {{
                        body {{
                            background-color: white;
                            padding: 0;
                        }}
                        .container {{
                            box-shadow: none;
                            max-width: 100%;
                        }}
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🏥 HOSPITAL INVOICE</h1>
                        <p>Advanced Hospital Management System</p>
                        <p>Professional Healthcare Services</p>
                    </div>

                    <div class="invoice-info">
                        <div>
                            <div class="info-box">
                                <strong>Invoice Number:</strong>
                                <span>INV-{bill[0]:05d}</span>
                            </div>
                            <div class="info-box" style="margin-top: 10px;">
                                <strong>Patient:</strong>
                                <span>{bill[12]}</span>
                            </div>
                            <div class="info-box" style="margin-top: 10px;">
                                <strong>Patient Phone:</strong>
                                <span>{bill[13] if bill[13] else 'N/A'}</span>
                            </div>
                        </div>
                        <div>
                            <div class="info-box">
                                <strong>Invoice Date:</strong>
                                <span>{bill[11].split(' ')[0] if bill[11] else 'N/A'}</span>
                            </div>
                            <div class="info-box" style="margin-top: 10px;">
                                <strong>Doctor:</strong>
                                <span>{bill[14]}</span>
                            </div>
                            <div class="info-box" style="margin-top: 10px;">
                                <strong>Payment Status:</strong>
                                <span>{bill[9]}</span>
                            </div>
                        </div>
                    </div>

                    <table>
                        <thead>
                            <tr>
                                <th>Description</th>
                                <th class="amount">Amount</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Consultation Fee</td>
                                <td class="amount">UGX {bill[4]:,.0f}</td>
                            </tr>
            """

            # Add medicine cost if present
            if bill[5] > 0:
                html_content += f"""
                            <tr>
                                <td>Medicine Cost</td>
                                <td class="amount">UGX {bill[5]:,.0f}</td>
                            </tr>
                """

            # Add test cost if present
            if bill[6] > 0:
                html_content += f"""
                            <tr>
                                <td>Test Cost</td>
                                <td class="amount">UGX {bill[6]:,.0f}</td>
                            </tr>
                """

            # Add other charges if present
            if bill[7] > 0:
                html_content += f"""
                            <tr>
                                <td>Other Charges</td>
                                <td class="amount">UGX {bill[7]:,.0f}</td>
                            </tr>
                """

            html_content += f"""
                            <tr class="total-row">
                                <td>TOTAL AMOUNT</td>
                                <td class="amount">UGX {bill[8]:,.0f}</td>
                            </tr>
                        </tbody>
                    </table>

                    <div class="footer">
                        <p>Thank you for choosing our hospital. For any inquiries,
                           please contact us.</p>
                        <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                </div>
            </body>
            </html>
            """

            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)

            return True, filepath

        except Exception as e:
            return False, f"Error generating invoice: {str(e)}"
