import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { PredictResponse } from '../../models/social-media.model';

@Component({
  selector: 'app-sentiment-analysis',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './sentiment-analysis.component.html',
  styleUrls: ['./sentiment-analysis.component.css']
})
export class SentimentAnalysisComponent {
  inputText = '';
  loading = false;
  result: PredictResponse | null = null;
  error: string | null = null;

  constructor(private apiService: ApiService) {}

  analyze(): void {
    if (!this.inputText.trim()) return;

    this.loading = true;
    this.result = null;
    this.error = null;

    this.apiService.predictSentiment(this.inputText).subscribe({
      next: (res) => {
        this.result = res;
        this.loading = false;
      },
      error: (err) => {
        this.error = "Erreur lors de la prédiction. Vérifiez que le backend FastAPI est démarré.";
        this.loading = false;
        console.error(err);
      }
    });
  }
}
