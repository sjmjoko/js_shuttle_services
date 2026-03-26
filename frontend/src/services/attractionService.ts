import api from './api';
import type { Attraction } from '../types';

export const attractionService = {
  async list(params?: { region?: string; category?: string; limit?: number }): Promise<{
    attractions: Attraction[];
    count: number;
    nextToken?: string;
  }> {
    const { data } = await api.get('/attractions', { params });
    return data;
  },

  async getById(id: string): Promise<Attraction> {
    const { data } = await api.get(`/attractions/${id}`);
    return data;
  },
};
