import markdown
from weasyprint import html

def markdown_to_pdf(md_text: str, output_file="resume.pdf"):
    html = markdown.markdown(md_text)

    styled_html = f"""
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 40px;
                line-height: 1.6;
            }}
            h1 {{ font-size: 28px; }}
            h2 {{
                border-bottom: 1px solid #ccc;
                padding-bottom: 5px;
            }}
            ul {{
                padding-left: 20px;
            }}
        </style>
    </head>
    <body>
        {html}
    </body>
    </html>
    """

    HTML(string=styled_html).write_pdf(output_file)
    return output_file