import os
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report():
    # Chemins
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_PATH = os.path.join(BASE_DIR, 'bi', 'data', 'bi_dataset.csv')
    REPORT_PATH = os.path.join(BASE_DIR, 'bi', 'reports', 'AI_Social_Media_BI_Report.pdf')
    
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    
    # Chargement des données
    try:
        df = pd.read_csv(DATA_PATH)
    except Exception as e:
        print(f"Erreur lors du chargement des données : {e}")
        return

    # Statistiques basiques
    total_posts = len(df)
    total_likes = df['likes'].sum()
    total_comments = df['comments'].sum()
    total_shares = df['shares'].sum()
    avg_engagement = round(df['engagement_score'].mean(), 2)
    
    sentiment_counts = df['sentiment_prediction'].value_counts()
    
    # Initialisation du document PDF
    doc = SimpleDocTemplate(REPORT_PATH, pagesize=letter)
    styles = getSampleStyleSheet()
    
    title_style = styles['Title']
    title_style.textColor = colors.HexColor("#0D47A1")
    
    heading_style = styles['Heading2']
    heading_style.textColor = colors.HexColor("#1565C0")
    
    normal_style = styles['Normal']
    
    # Éléments du document
    elements = []
    
    # Titre
    elements.append(Paragraph("AI Social Media Analytics - BI Report", title_style))
    elements.append(Spacer(1, 20))
    
    # Introduction
    elements.append(Paragraph("Ce rapport présente les statistiques globales générées par le modèle d'Intelligence Artificielle sur les publications des réseaux sociaux.", normal_style))
    elements.append(Spacer(1, 15))
    
    # Section 1: KPI Overview
    elements.append(Paragraph("Executive Overview (KPIs)", heading_style))
    elements.append(Spacer(1, 10))
    
    kpi_data = [
        ["Indicateur", "Valeur"],
        ["Total Publications", f"{total_posts:,}"],
        ["Total Likes", f"{total_likes:,}"],
        ["Total Commentaires", f"{total_comments:,}"],
        ["Total Partages", f"{total_shares:,}"],
        ["Engagement Moyen", f"{avg_engagement}/100"]
    ]
    
    t_kpi = Table(kpi_data, colWidths=[200, 150])
    t_kpi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1565C0")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#E3F2FD")),
        ('GRID', (0, 0), (-1, -1), 1, colors.white)
    ]))
    elements.append(t_kpi)
    elements.append(Spacer(1, 20))
    
    # Section 2: Sentiment Distribution
    elements.append(Paragraph("Répartition des Sentiments (IA)", heading_style))
    elements.append(Spacer(1, 10))
    
    sentiment_data = [["Sentiment", "Nombre de Publications"]]
    for sentiment, count in sentiment_counts.items():
        sentiment_data.append([sentiment, f"{count:,}"])
        
    t_sentiment = Table(sentiment_data, colWidths=[200, 150])
    t_sentiment.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.white),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#E8F5E9")),
    ]))
    elements.append(t_sentiment)
    elements.append(Spacer(1, 20))
    
    # Note de fin
    elements.append(Paragraph("Pour une analyse interactive complète, veuillez ouvrir le fichier .pbix dans Power BI Desktop ou accéder au Dashboard Angular.", normal_style))
    
    # Générer le PDF
    doc.build(elements)
    print(f"✅ Rapport PDF généré avec succès : {REPORT_PATH}")

if __name__ == "__main__":
    generate_pdf_report()
