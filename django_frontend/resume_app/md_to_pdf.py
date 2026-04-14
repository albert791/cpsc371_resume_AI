from playwright.sync_api import sync_playwright
import markdown
import os


def markdown_to_pdf(md_text: str, filename="resume.pdf"):
    # Desktop path (Mac)
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    output_path = os.path.join(desktop_path, filename)

    # Convert Markdown → HTML
    html_content = markdown.markdown(
        md_text,
        extensions=["extra", "tables", "fenced_code"]
    )

    # Styled HTML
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
                font-family: 'Segoe UI', Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}

            h1 {{
                font-size: 32px;
                margin-bottom: 5px;
            }}

            h2 {{
                font-size: 20px;
                border-bottom: 2px solid #444;
                padding-bottom: 4px;
                margin-top: 20px;
            }}

            h3 {{
                font-size: 16px;
                margin-top: 10px;
            }}

            p {{
                margin: 5px 0;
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

    # Generate PDF using Playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        page.set_content(full_html, wait_until="networkidle")

        page.pdf(
            path=output_path,
            format="A4"
        )

        browser.close()

    print(f"✅ PDF generated at: {output_path}")

    # Auto-open PDF (Mac)
    os.system(f"open '{output_path}'")

    return output_path


# =========================
# TEST RUN
# =========================
if __name__ == "__main__":
    sample_md = """
# Mayank Chawda

## Summary
Computer Science student focused on AI and Full Stack Development.

## Skills
- Python
- Java
- Angular
- .NET
- SQL

## Projects
- Resume Parser AI
- Todo App (Angular + .NET)

## Experience
- Full Stack Development Intern
"""

    markdown_to_pdf(sample_md)