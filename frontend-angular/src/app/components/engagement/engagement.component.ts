import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { EngagementData } from '../../models/social-media.model';

@Component({
  selector: 'app-engagement',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './engagement.component.html',
  styleUrls: ['./engagement.component.css']
})
export class EngagementComponent implements OnInit {
  engagement: EngagementData = { total_posts: 0, likes: 0, comments: 0, shares: 0, average_engagement: 0 };
  
  // Données de simulation des plateformes demandées (Twitter, Instagram, Reddit)
  platformsData = [
    { name: 'Twitter', likes: 18500, comments: 4500, shares: 3200, score: 62.4 },
    { name: 'Instagram', likes: 25000, comments: 5500, shares: 1200, score: 71.8 },
    { name: 'Reddit', likes: 6500, comments: 2000, shares: 3600, score: 48.2 }
  ];

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.apiService.getEngagement().subscribe(data => {
      this.engagement = data;
    });
  }
}
