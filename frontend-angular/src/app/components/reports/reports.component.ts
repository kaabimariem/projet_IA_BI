import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';

interface ModelResultRow {
  model: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1Score: number;
}

@Component({
  selector: 'app-reports',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './reports.component.html',
  styleUrls: ['./reports.component.css']
})
export class ReportsComponent implements OnInit {
  systemVersion = '2026.1.0';
  lastTrainDate = '2026-07-11 21:45:50';
  isLoading = true;
  errorMessage = '';
  totalModels = 0;
  bestModel = '';
  modelResults: ModelResultRow[] = [];

  async ngOnInit(): Promise<void> {
    try {
      const response = await fetch('assets/model_results.csv');
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const csvText = await response.text();
      this.modelResults = this.parseCsv(csvText);
      this.totalModels = this.modelResults.length;
      this.bestModel = this.getBestModel(this.modelResults);
    } catch {
      this.errorMessage = 'Impossible de charger assets/model_results.csv.';
    } finally {
      this.isLoading = false;
    }
  }

  private parseCsv(csvText: string): ModelResultRow[] {
    const lines = csvText.trim().split(/\r?\n/);
    if (lines.length <= 1) {
      return [];
    }

    return lines.slice(1).map((line) => {
      const [model, accuracy, precision, recall, f1Score] = this.splitCsvLine(line);
      return {
        model,
        accuracy: Number(accuracy),
        precision: Number(precision),
        recall: Number(recall),
        f1Score: Number(f1Score)
      };
    });
  }

  private splitCsvLine(line: string): string[] {
    const values: string[] = [];
    let current = '';
    let insideQuotes = false;

    for (let index = 0; index < line.length; index += 1) {
      const character = line[index];
      if (character === '"') {
        insideQuotes = !insideQuotes;
        continue;
      }

      if (character === ',' && !insideQuotes) {
        values.push(current.trim());
        current = '';
        continue;
      }

      current += character;
    }

    values.push(current.trim());
    return values;
  }

  private getBestModel(results: ModelResultRow[]): string {
    if (!results.length) {
      return 'N/A';
    }

    const best = results.reduce((currentBest, candidate) => (
      candidate.accuracy > currentBest.accuracy ? candidate : currentBest
    ));

    return best.model;
  }
}
