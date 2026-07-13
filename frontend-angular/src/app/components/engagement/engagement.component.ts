import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { EngagementData, PlatformEngagementData } from '../../models/social-media.model';

@Component({
  selector: 'app-engagement',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './engagement.component.html',
  styleUrls: ['./engagement.component.css']
})
export class EngagementComponent implements OnInit {
  engagement: EngagementData = { total_posts: 0, likes: 0, comments: 0, shares: 0, average_engagement: 0 };
  platformsData: PlatformEngagementData[] = [];

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.apiService.getEngagement().subscribe(data => {
      this.engagement = data;
    });

    this.apiService.getEngagementPlatforms().subscribe(data => {
      this.platformsData = data;
    });
  }
}
