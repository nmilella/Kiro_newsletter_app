"""PDF Generation Service for creating formatted newsletters."""

import os
from datetime import datetime
from typing import List, Dict
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Frame
from reportlab.lib.enums import TA_LEFT, TA_CENTER

from app.models.article import Article
from app.utils.logger import get_logger


logger = get_logger(__name__)


class PDFGenerationService:
    """Service for generating PDF newsletters from articles."""
    
    # AXA blue color scheme
    AXA_BLUE = HexColor('#00008F')
    LIGHT_GRAY = HexColor('#F0F0F0')
    DARK_GRAY = HexColor('#333333')
    
    def __init__(self, output_path: str = 'pdfs'):
        """
        Initialize the PDF generation service.
        
        Args:
            output_path: Directory path where PDFs will be saved
        """
        self.output_path = output_path
        os.makedirs(output_path, exist_ok=True)
    
    def generate_newsletter(self, articles: List[Article]) -> str:
        """
        Generate a formatted PDF newsletter from articles.
        
        Args:
            articles: List of Article objects to include in the newsletter
            
        Returns:
            Full path to the generated PDF file
        """
        logger.info(f"Starting PDF generation with {len(articles)} articles")
        
        # Generate timestamp-based filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'newsletter_{timestamp}.pdf'
        filepath = os.path.join(self.output_path, filename)
        
        logger.debug(f"PDF will be saved to: {filepath}")
        
        # Create PDF canvas
        c = canvas.Canvas(filepath, pagesize=letter)
        page_width, page_height = letter
        
        # Track current y position
        y_position = page_height - 0.75 * inch
        page_num = 1
        
        # Create header
        y_position = self._create_header(c, datetime.now().strftime('%B %d, %Y'), y_position)
        
        # Group articles by topic
        grouped_articles = self._group_articles_by_topic(articles)
        
        # Create content for each topic
        for topic, topic_articles in grouped_articles.items():
            # Check if we need a new page for the topic section
            if y_position < 2 * inch:
                self._create_footer(c, page_num, page_height)
                c.showPage()
                page_num += 1
                y_position = page_height - 0.75 * inch
            
            # Create topic section
            y_position = self._create_topic_section(c, topic, y_position, page_width)
            
            # Create article sections
            for article in topic_articles:
                # Check if we need a new page
                if y_position < 2.5 * inch:
                    self._create_footer(c, page_num, page_height)
                    c.showPage()
                    page_num += 1
                    y_position = page_height - 0.75 * inch
                
                y_position = self._create_article_section(c, article, y_position, page_width)
        
        # Create footer on last page
        self._create_footer(c, page_num, page_height)
        
        # Save PDF
        c.save()
        
        logger.info(f"PDF newsletter generated successfully: {filename}")
        
        return filepath

    def _create_header(self, c: canvas.Canvas, date: str, y_position: float) -> float:
        """
        Create newsletter header with AXA Italy branding and date.
        
        Args:
            c: ReportLab canvas object
            date: Date string to display
            y_position: Current y position on the page
            
        Returns:
            Updated y position after header
        """
        page_width, _ = letter
        
        # Draw AXA Italy branding
        c.setFont('Helvetica-Bold', 24)
        c.setFillColor(self.AXA_BLUE)
        c.drawCentredString(page_width / 2, y_position, 'AXA Italy')
        
        y_position -= 30
        
        # Draw newsletter title
        c.setFont('Helvetica-Bold', 20)
        c.drawCentredString(page_width / 2, y_position, 'Weekly Newsletter')
        
        y_position -= 25
        
        # Draw date
        c.setFont('Helvetica', 12)
        c.setFillColor(self.DARK_GRAY)
        c.drawCentredString(page_width / 2, y_position, date)
        
        y_position -= 20
        
        # Draw separator line
        c.setStrokeColor(self.AXA_BLUE)
        c.setLineWidth(2)
        c.line(0.75 * inch, y_position, page_width - 0.75 * inch, y_position)
        
        y_position -= 30
        
        return y_position
    
    def _group_articles_by_topic(self, articles: List[Article]) -> Dict[str, List[Article]]:
        """
        Group articles by their primary topic for organized presentation.
        
        Args:
            articles: List of Article objects
            
        Returns:
            Dictionary mapping topic names to lists of articles
        """
        grouped = {}
        
        for article in articles:
            # Use the first topic as primary, or "General" if no topics
            primary_topic = article.topics[0] if article.topics else "General"
            
            if primary_topic not in grouped:
                grouped[primary_topic] = []
            
            grouped[primary_topic].append(article)
        
        return grouped
    
    def _create_topic_section(self, c: canvas.Canvas, topic: str, y_position: float, page_width: float) -> float:
        """
        Create a section heading for a specific topic.
        
        Args:
            c: ReportLab canvas object
            topic: Topic name
            y_position: Current y position on the page
            page_width: Width of the page
            
        Returns:
            Updated y position after topic section
        """
        # Draw topic heading
        c.setFont('Helvetica-Bold', 16)
        c.setFillColor(self.AXA_BLUE)
        c.drawString(0.75 * inch, y_position, topic.upper())
        
        y_position -= 25
        
        return y_position

    def _create_article_section(self, c: canvas.Canvas, article: Article, y_position: float, page_width: float) -> float:
        """
        Format and add an article to the PDF with topic tags, title, summary, and link.
        
        Args:
            c: ReportLab canvas object
            article: Article object to format
            y_position: Current y position on the page
            page_width: Width of the page
            
        Returns:
            Updated y position after article section
        """
        left_margin = 0.75 * inch
        right_margin = page_width - 0.75 * inch
        content_width = right_margin - left_margin
        
        # Draw topic tags as colored badges
        x_position = left_margin
        c.setFont('Helvetica', 8)
        
        for topic in article.topics[:3]:  # Limit to 3 tags for space
            # Calculate tag width
            tag_text = f" {topic} "
            tag_width = c.stringWidth(tag_text, 'Helvetica', 8) + 8
            
            # Draw tag background
            c.setFillColor(self.AXA_BLUE)
            c.roundRect(x_position, y_position - 10, tag_width, 14, 3, fill=1, stroke=0)
            
            # Draw tag text
            c.setFillColor(HexColor('#FFFFFF'))
            c.drawString(x_position + 4, y_position - 8, tag_text)
            
            x_position += tag_width + 5
        
        y_position -= 25
        
        # Draw article title
        c.setFont('Helvetica-Bold', 14)
        c.setFillColor(self.DARK_GRAY)
        
        # Wrap title if too long
        title_lines = self._wrap_text(article.title, content_width, 'Helvetica-Bold', 14, c)
        for line in title_lines[:2]:  # Limit to 2 lines
            c.drawString(left_margin, y_position, line)
            y_position -= 18
        
        y_position -= 5
        
        # Draw article summary/description
        c.setFont('Helvetica', 10)
        c.setFillColor(self.DARK_GRAY)
        
        # Wrap description
        desc_lines = self._wrap_text(article.description, content_width, 'Helvetica', 10, c)
        for line in desc_lines[:4]:  # Limit to 4 lines
            c.drawString(left_margin, y_position, line)
            y_position -= 14
        
        y_position -= 5
        
        # Draw source
        c.setFont('Helvetica', 9)
        c.setFillColor(self.DARK_GRAY)
        source_text = f"Source: {article.source}"
        c.drawString(left_margin, y_position, source_text)
        
        y_position -= 14
        
        # Draw URL (complete, with wrapping if needed)
        c.setFont('Helvetica', 8)
        c.setFillColor(self.AXA_BLUE)
        
        # Wrap URL if too long
        url_lines = self._wrap_url(article.url, content_width, c)
        for url_line in url_lines:
            c.drawString(left_margin, y_position, url_line)
            y_position -= 11
        
        y_position -= 10
        
        # Draw separator line
        c.setStrokeColor(self.LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(left_margin, y_position, right_margin, y_position)
        
        y_position -= 20
        
        return y_position
    
    def _wrap_text(self, text: str, max_width: float, font_name: str, font_size: int, c: canvas.Canvas) -> List[str]:
        """
        Wrap text to fit within a specified width.
        
        Args:
            text: Text to wrap
            max_width: Maximum width in points
            font_name: Font name
            font_size: Font size
            c: Canvas object for measuring text width
            
        Returns:
            List of wrapped text lines
        """
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_width = c.stringWidth(test_line, font_name, font_size)
            
            if test_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else ['']
    
    def _wrap_url(self, url: str, max_width: float, c: canvas.Canvas) -> List[str]:
        """
        Wrap URL to fit within a specified width, breaking at appropriate characters.
        
        Args:
            url: URL to wrap
            max_width: Maximum width in points
            c: Canvas object for measuring text width
            
        Returns:
            List of wrapped URL lines
        """
        font_name = 'Helvetica'
        font_size = 8
        
        # If URL fits in one line, return it as is
        if c.stringWidth(url, font_name, font_size) <= max_width:
            return [url]
        
        lines = []
        current_line = ""
        
        # Break URL at slashes, question marks, ampersands, etc.
        # This makes URLs more readable when wrapped
        break_chars = ['/', '?', '&', '=', '-', '_']
        
        i = 0
        while i < len(url):
            char = url[i]
            test_line = current_line + char
            test_width = c.stringWidth(test_line, font_name, font_size)
            
            if test_width <= max_width:
                current_line += char
                i += 1
            else:
                # Try to break at a good position
                if current_line:
                    # Look back for a break character
                    break_pos = -1
                    for j in range(len(current_line) - 1, max(0, len(current_line) - 20), -1):
                        if current_line[j] in break_chars:
                            break_pos = j + 1
                            break
                    
                    if break_pos > 0:
                        # Break at the character
                        lines.append(current_line[:break_pos])
                        current_line = current_line[break_pos:]
                    else:
                        # No good break point, just break here
                        lines.append(current_line)
                        current_line = ""
                else:
                    # Single character doesn't fit (shouldn't happen normally)
                    current_line += char
                    i += 1
        
        if current_line:
            lines.append(current_line)
        
        return lines if lines else [url]
    
    def _create_footer(self, c: canvas.Canvas, page_num: int, page_height: float) -> None:
        """
        Add footer with AXA Italy branding and page numbers.
        
        Args:
            c: ReportLab canvas object
            page_num: Current page number
            page_height: Height of the page
        """
        page_width, _ = letter
        footer_y = 0.5 * inch
        
        # Draw separator line
        c.setStrokeColor(self.AXA_BLUE)
        c.setLineWidth(1)
        c.line(0.75 * inch, footer_y + 20, page_width - 0.75 * inch, footer_y + 20)
        
        # Draw footer text
        c.setFont('Helvetica', 9)
        c.setFillColor(self.DARK_GRAY)
        c.drawString(0.75 * inch, footer_y, 'AXA Italy - Internal Communications')
        
        # Draw page number
        c.drawRightString(page_width - 0.75 * inch, footer_y, f'Page {page_num}')
