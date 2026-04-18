from playwright.sync_api import sync_playwright
import markdown
import os
import platform


def get_desktop_path():
    """Cross-platform desktop path"""
    home = os.path.expanduser("~")

    if platform.system() == "Windows":
        return os.path.join(home, "Desktop")
    elif platform.system() == "Darwin":  # macOS
        return os.path.join(home, "Desktop")
    else:  # Linux
        return os.path.join(home, "Desktop")


def markdown_to_pdf(md_text: str, filename="resume.pdf", save_to_desktop=True):
    # Decide output path
    if save_to_desktop:
        desktop_path = get_desktop_path()
        os.makedirs(desktop_path, exist_ok=True)
        output_path = os.path.join(desktop_path, filename)
    else:
        output_path = os.path.abspath(filename)

    # Convert Markdown → HTML
    html_content = markdown.markdown(
        md_text,
        extensions=["extra", "tables", "fenced_code"]
    )

    # Professional Resume HTML Template
    full_html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            @page {{
                size: A4;
                margin: 16mm;
            }}

            body {{
                font-family: Arial, Helvetica, sans-serif;
                font-size: 11pt;
                line-height: 1.4;
                color: #000;
                max-width: 800px;
                margin: auto;
            }}

            h1 {{
                font-size: 24pt;
                text-align: center;
                margin-bottom: 4px;
            }}

            h2 {{
                font-size: 13pt;
                border-bottom: 1px solid #000;
                margin-top: 14px;
                margin-bottom: 6px;
                padding-bottom: 2px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}

            h3 {{
                font-size: 11.5pt;
                margin: 4px 0;
                font-weight: bold;
            }}

            p {{
                margin: 2px 0;
            }}

            ul {{
                margin: 4px 0 8px 18px;
                padding: 0;
            }}

            li {{
                margin-bottom: 3px;
            }}

            strong {{
                font-weight: bold;
            }}

            body > p:first-of-type {{
                text-align: center;
                font-size: 10.5pt;
                margin-bottom: 8px;
            }}
        </style>
    </head>

    <body>
        {html_content}
    </body>
    </html>
    """

    # Generate PDF
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        page.set_content(full_html)
        page.wait_for_timeout(500)

        page.pdf(
            path=output_path,
            format="A4",
            print_background=True
        )

        browser.close()

    print(f"✅ PDF generated at: {output_path}")

    return output_path


# =========================
# TEST RUN
# =========================
if __name__ == "__main__":
    sample_md = """
# Dvij Pandya
mayank@email.com | +1-123-456-7890 | LinkedIn | GitHub

## Summary
Computer Science student focused on AI and Full Stack Development.

## Skills
Python • Java • Angular • .NET • SQL

## Experience
### Full Stack Development Intern | Company Name | 2024
- Built scalable web applications using React and Node.js
- Improved API performance by 30%
- Collaborated with cross-functional teams

## Projects
### Resume Parser AI
- Developed AI system to extract structured data from resumes
- Used NLP and LangGraph for automation

## Education
University of Northern British Columbia  
Bachelor of Computer Science (Expected 2026)
"""

    markdown_to_pdf(sample_md, "resume.pdf", save_to_desktop=True)