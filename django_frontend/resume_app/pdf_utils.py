import os
import tempfile
from playwright.sync_api import sync_playwright
import markdown


def markdown_to_pdf_file(md_text: str, output_path: str):
    html_content = markdown.markdown(
        md_text,
        extensions=["extra", "tables", "fenced_code"]
    )

    full_html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            @page {{
                size: A4;
                margin: 20mm;
            }}

            body {{
                font-family: Arial, sans-serif;
                line-height: 1.5;
                color: #222;
                font-size: 14px;
            }}

            h1 {{
                font-size: 28px;
                margin-bottom: 4px;
            }}

            h2 {{
                font-size: 18px;
                border-bottom: 1px solid #444;
                padding-bottom: 4px;
                margin-top: 20px;
            }}

            h3 {{
                font-size: 15px;
                margin-top: 12px;
            }}

            p {{
                margin: 6px 0;
            }}

            ul {{
                padding-left: 20px;
            }}

            li {{
                margin-bottom: 4px;
            }}

            strong {{
                color: #000;
            }}

            code {{
                background: #f4f4f4;
                padding: 2px 4px;
                border-radius: 4px;
            }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(full_html, wait_until="networkidle")
        page.pdf(path=output_path, format="A4")
        browser.close()