import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { SentimentData, EmotionData, HashtagData, EngagementData, PlatformEngagementData, PredictResponse } from '../models/social-media.model';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private apiUrl = 'http://localhost:8001/api';

  constructor(private http: HttpClient) {}

  getSentiments(): Observable<SentimentData> {
    return this.http.get<SentimentData>(`${this.apiUrl}/sentiments`);
  }

  getEmotions(): Observable<EmotionData> {
    return this.http.get<EmotionData>(`${this.apiUrl}/emotions`);
  }

  getHashtags(): Observable<HashtagData[]> {
    return this.http.get<HashtagData[]>(`${this.apiUrl}/hashtags`);
  }

  getEngagement(): Observable<EngagementData> {
    return this.http.get<EngagementData>(`${this.apiUrl}/engagement`);
  }

  getEngagementPlatforms(): Observable<PlatformEngagementData[]> {
    return this.http.get<PlatformEngagementData[]>(`${this.apiUrl}/engagement/platforms`);
  }

  predictSentiment(text: string): Observable<PredictResponse> {
    return this.http.post<PredictResponse>(`${this.apiUrl}/predict`, { text });
  }
}
