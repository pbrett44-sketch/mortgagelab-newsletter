"""
Christmas edition - a one-off festive look for the last newsletter of 2026.

Same content and same layout as the normal dark template, dressed up: a
red, gold and green ribbon, a "Christmas Edition" label, a greeting card from
the team above the stories, and snowflake dividers.

It switches itself on and off by date (see CHRISTMAS_FROM / CHRISTMAS_UNTIL),
so the first newsletter of January goes back to the normal template with no
one having to remember. This file, and the pick_formatter() call in
generate_newsletter.py, can be deleted any time after that.

All festive symbols are written as HTML entities so the file stays plain ASCII.
"""

from datetime import date

from html_formatter import HTMLFormatter

# Inclusive. Hard-coded to 2026 on purpose: this is a one-off, not an annual.
CHRISTMAS_FROM = date(2026, 12, 18)
CHRISTMAS_UNTIL = date(2026, 12, 31)

GREETING_HEADLINE = "Merry Christmas"
GREETING_LINE = "and a happy and successful New Year"
GREETING_FROM = "From all of the Mortgage Lab team"

TREE = "&#127876;"       # Christmas tree
SNOWFLAKE = "&#10052;"   # snowflake
STAR = "&#10022;"        # four-pointed star


class ChristmasFormatter(HTMLFormatter):
    XMAS_RED = "#c8102e"
    XMAS_GREEN = "#1f8a4c"
    XMAS_GOLD = "#e8c268"
    XMAS_CARD_BG = "#10281d"    # deep festive green, sits on the dark theme

    def _convert_to_html(self, content: str) -> str:
        html = super()._convert_to_html(content)
        # Section headings: gold underline instead of lilac
        return html.replace(
            f'border-bottom: 2px solid {self.BRAND_LILAC};">',
            f'border-bottom: 2px solid {self.XMAS_GOLD};">',
        )

    def _section_divider(self) -> str:
        """Red-to-gold line, a snowflake, gold-to-green line"""
        line = 'height: 2px; border-radius: 2px; font-size: 0; line-height: 0;'
        return f'''
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
    <tr>
        <td width="44%" style="padding: 30px 0;">
            <div style="{line} background-color: {self.XMAS_RED}; background: linear-gradient(to right, {self.XMAS_RED}, {self.XMAS_GOLD});">&nbsp;</div>
        </td>
        <td width="12%" align="center" style="padding: 30px 0; font-size: 16px; line-height: 16px; color: {self.XMAS_GOLD};">{SNOWFLAKE}</td>
        <td width="44%" style="padding: 30px 0;">
            <div style="{line} background-color: {self.XMAS_GREEN}; background: linear-gradient(to right, {self.XMAS_GOLD}, {self.XMAS_GREEN});">&nbsp;</div>
        </td>
    </tr>
</table>
'''

    def _ribbon(self) -> str:
        """A thin striped ribbon of solid table cells (no gradients, so it
        looks the same in every mail app)."""
        colours = [self.XMAS_RED, self.XMAS_GOLD, self.XMAS_GREEN] * 4
        cells = ''.join(
            f'<td height="6" style="height: 6px; font-size: 0; line-height: 0; background-color: {c};">&nbsp;</td>'
            for c in colours
        )
        return (
            '<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">'
            f'<tr>{cells}</tr></table>'
        )

    def _greeting_card(self) -> str:
        """The team's Christmas message, shown above the stories."""
        return f'''<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="margin: 0 0 30px 0;">
    <tr>
        <td align="center" style="padding: 28px 24px 26px 24px; background-color: {self.XMAS_CARD_BG}; border: 1px solid {self.XMAS_GOLD}; border-radius: 8px;">
            <p style="margin: 0 0 6px 0; font-size: 34px; line-height: 40px;">{TREE}</p>
            <p style="margin: 0; font-family: Georgia, 'Times New Roman', serif; font-size: 32px; line-height: 40px; font-weight: 400; color: {self.XMAS_GOLD};">{GREETING_HEADLINE}</p>
            <p style="margin: 6px 0 0 0; font-family: Georgia, 'Times New Roman', serif; font-size: 17px; line-height: 26px; font-style: italic; color: {self.BRAND_TEXT};">{GREETING_LINE}</p>
            <p style="margin: 14px 0 12px 0; font-size: 12px; line-height: 12px; letter-spacing: 8px; color: {self.XMAS_GOLD};">{STAR}{SNOWFLAKE}{STAR}</p>
            <p style="margin: 0; font-size: 12px; font-weight: 600; letter-spacing: 2px; text-transform: uppercase; color: {self.BRAND_LILAC};">{GREETING_FROM}</p>
        </td>
    </tr>
</table>
'''

    def _build_html_template(self, content: str, date: str) -> str:
        """The normal template with the festive header, card and footer."""

        html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>mortgagelab.ai Weekly AI Newsletter</title>
    <!--[if mso]>
    <noscript>
        <xml>
            <o:OfficeDocumentSettings>
                <o:PixelsPerInch>96</o:PixelsPerInch>
            </o:OfficeDocumentSettings>
        </xml>
    </noscript>
    <![endif]-->
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; line-height: 1.6; color: {self.BRAND_TEXT}; background-color: {self.BRAND_DARK_BG};">
    <!-- Outer wrapper with dark background -->
    <table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%" style="background-color: {self.BRAND_DARK_BG};">
        <tr>
            <td align="center" style="padding: 20px 10px;">

                <!-- Inner content area -->
                <table role="presentation" cellspacing="0" cellpadding="0" border="0" width="600" style="max-width: 600px; background-color: {self.BRAND_CONTENT_BG}; border-radius: 8px; overflow: hidden;">

                    <!-- Festive ribbon -->
                    <tr>
                        <td style="padding: 0; font-size: 0; line-height: 0;">{self._ribbon()}</td>
                    </tr>

                    <!-- Header with Logo -->
                    <tr>
                        <td align="center" style="padding: 26px 40px 20px 40px; border-bottom: 3px solid {self.XMAS_RED}; background-color: {self.BRAND_CONTENT_BG};">
                            <p style="margin: 0 0 14px 0; font-size: 13px; line-height: 13px; letter-spacing: 14px; color: {self.XMAS_GOLD};">{STAR}{SNOWFLAKE}{STAR}{SNOWFLAKE}{STAR}</p>
                            <img src="{self.LOGO_URL}" alt="mortgagelab.ai" width="180" height="180" style="display: block; width: 180px; height: auto; max-width: 180px; border: 0;">
                            <p style="margin: 16px 0 0 0; font-size: 12px; font-weight: 700; letter-spacing: 3px; text-transform: uppercase; color: {self.XMAS_GOLD};">{TREE}&nbsp; Christmas Edition &nbsp;{TREE}</p>
                            <p style="margin: 8px 0 5px 0; font-size: 14px; color: {self.BRAND_TEXT};">Weekly AI Newsletter for the UK Mortgage Industry</p>
                            {self._build_sponsor_strip()}
                            <p style="margin: 5px 0 0 0; font-size: 12px; color: {self.BRAND_MUTED};">{date}</p>
                        </td>
                    </tr>

                    <!-- Main Content -->
                    <tr>
                        <td style="padding: 30px 40px; background-color: {self.BRAND_CONTENT_BG};">
                            {self._greeting_card()}
                            {content}
                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td align="center" style="padding: 30px 40px; border-top: 2px solid {self.XMAS_GOLD}; background-color: {self.BRAND_CONTENT_BG};">
                            <p style="margin: 0 0 14px 0; font-family: Georgia, 'Times New Roman', serif; font-size: 16px; font-style: italic; color: {self.XMAS_GOLD};">{TREE}&nbsp; Merry Christmas from all of us at Mortgage Lab &nbsp;{TREE}</p>
                            <p style="margin: 0 0 10px 0; font-size: 12px; color: {self.BRAND_MUTED};">You're receiving this because you subscribed to the mortgagelab.ai newsletter.</p>
                            <p style="margin: 0; font-size: 12px;">
                                <a href="*|UNSUB|*" style="color: {self.BRAND_PURPLE}; text-decoration: none;">Unsubscribe</a>
                                <span style="color: {self.BRAND_LILAC};"> | </span>
                                <a href="https://mortgagelab.ai" style="color: {self.BRAND_PURPLE}; text-decoration: none;">Visit mortgagelab.ai</a>
                            </p>
                        </td>
                    </tr>

                    <!-- Festive ribbon -->
                    <tr>
                        <td style="padding: 0; font-size: 0; line-height: 0;">{self._ribbon()}</td>
                    </tr>

                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""

        return html


def pick_formatter(today: date = None) -> HTMLFormatter:
    """The Christmas formatter inside the festive window, otherwise the
    normal one."""
    today = today or date.today()
    if CHRISTMAS_FROM <= today <= CHRISTMAS_UNTIL:
        print("  Christmas edition: using the festive template")
        return ChristmasFormatter()
    return HTMLFormatter()
