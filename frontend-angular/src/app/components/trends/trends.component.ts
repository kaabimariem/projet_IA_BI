import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { HashtagData, EmotionData } from '../../models/social-media.model';

@Component({
  selector: 'app-trends',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './trends.component.html',
  styleUrls: ['./trends.component.css']
})
export class TrendsComponent implements OnInit {
  hashtags: HashtagData[] = [];
  emotions: EmotionData = { happy: 0, angry: 0, sad: 0, neutral: 0 };
  trendingTopic = '#IA_Analytics_2026';

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.apiService.getHashtags().subscribe(data => {
      this.hashtags = data;
    });

    this.apiService.getEmotions().subscribe(data => {
      this.emotions = data;
    });
  }
}
