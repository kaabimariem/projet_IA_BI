import { Component, OnInit, ElementRef, ViewChild, AfterViewInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { SentimentData, HashtagData, EngagementData } from '../../models/social-media.model';
import Chart from 'chart.js/auto';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent implements OnInit, AfterViewInit {
  sentiment: SentimentData = { positive: 0, negative: 0, neutral: 0 };
  engagement: EngagementData = { total_posts: 0, likes: 0, comments: 0, shares: 0, average_engagement: 0 };
  hashtags: HashtagData[] = [];
  dominantSentiment = 'Chargement...';

  @ViewChild('pieCanvas') pieCanvas!: ElementRef;
  @ViewChild('barCanvas') barCanvas!: ElementRef;

  pieChart: any;
  barChart: any;

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.apiService.getEngagement().subscribe(data => {
      this.engagement = data;
    });

    this.apiService.getHashtags().subscribe(data => {
      this.hashtags = data;
      if (this.barChart) {
        this.updateBarChart();
      }
    });

    this.apiService.getSentiments().subscribe(data => {
      this.sentiment = data;
      this.calculateDominantSentiment();
      if (this.pieChart) {
        this.updatePieChart();
      }
    });
  }

  ngAfterViewInit(): void {
    this.initPieChart();
    this.initBarChart();
  }

  calculateDominantSentiment(): void {
    const { positive, negative, neutral } = this.sentiment;
    if (positive > negative && positive > neutral) {
      this.dominantSentiment = 'Positif';
    } else if (negative > positive && negative > neutral) {
      this.dominantSentiment = 'Négatif';
    } else {
      this.dominantSentiment = 'Neutre';
    }
  }

  initPieChart(): void {
    const ctx = this.pieCanvas.nativeElement.getContext('2d');
    this.pieChart = new Chart(ctx, {
      type: 'pie',
      data: {
        labels: ['Positif', 'Négatif', 'Neutre'],
        datasets: [{
          data: [this.sentiment.positive, this.sentiment.negative, this.sentiment.neutral],
          backgroundColor: ['#2ECC71', '#E85C45', '#F39C12'],
          borderColor: '#161b22',
          borderWidth: 2
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: {
            position: 'bottom',
            labels: { color: '#c9d1d9' }
          }
        }
      }
    });
  }

  initBarChart(): void {
    const ctx = this.barCanvas.nativeElement.getContext('2d');
    this.barChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: this.hashtags.map(h => h.hashtag),
        datasets: [{
          label: 'Nombre d\'occurrences',
          data: this.hashtags.map(h => h.count),
          backgroundColor: '#58a6ff',
          borderColor: '#1f6feb',
          borderWidth: 1
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false }
        },
        scales: {
          x: { ticks: { color: '#c9d1d9' } },
          y: { ticks: { color: '#c9d1d9' } }
        }
      }
    });
  }

  updatePieChart(): void {
    this.pieChart.data.datasets[0].data = [
      this.sentiment.positive,
      this.sentiment.negative,
      this.sentiment.neutral
    ];
    this.pieChart.update();
  }

  updateBarChart(): void {
    this.barChart.data.labels = this.hashtags.map(h => h.hashtag);
    this.barChart.data.datasets[0].data = this.hashtags.map(h => h.count);
    this.barChart.update();
  }
}
