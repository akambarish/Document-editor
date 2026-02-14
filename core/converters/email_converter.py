"""
Converter for email files (.eml).

Parses the email using *mail-parser* and renders the headers and body as
Markdown.
"""

from pathlib import Path

from core.converters.base import BaseConverter, ConversionResult


class EmailConverter(BaseConverter):
    """Convert .eml files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        try:
            import mailparser

            mail = mailparser.parse_from_file(str(file_path))

            parts: list[str] = [f"# {file_path.name}\n"]

            # Headers table
            parts.append("## Headers\n")
            parts.append("| Field | Value |")
            parts.append("|-------|-------|")
            parts.append(f"| **From** | {mail.from_[0][1] if mail.from_ else 'N/A'} |")
            parts.append(
                f"| **To** | {', '.join(addr[1] for addr in mail.to) if mail.to else 'N/A'} |"
            )
            parts.append(f"| **Subject** | {mail.subject or 'N/A'} |")
            parts.append(f"| **Date** | {mail.date or 'N/A'} |")
            parts.append("")

            # Body
            body = (mail.text_plain[0] if mail.text_plain else "") or ""
            if not body and mail.text_html:
                body = mail.text_html[0]
            body = body.strip()

            if body:
                parts.append("## Body\n")
                parts.append(body)
                parts.append("")

            # Attachments list
            if mail.attachments:
                parts.append("## Attachments\n")
                for att in mail.attachments:
                    name = att.get("filename", "unknown")
                    size = len(att.get("payload", b""))
                    parts.append(f"- {name} ({size} bytes)")
                parts.append("")

            return ConversionResult(success=True, markdown="\n".join(parts))

        except ImportError:
            return ConversionResult(
                success=False,
                error_message="mail-parser is not installed. Run: pip install mail-parser",
            )
        except Exception as exc:
            return ConversionResult(
                success=False,
                error_message=f"Email conversion failed: {exc}",
            )
