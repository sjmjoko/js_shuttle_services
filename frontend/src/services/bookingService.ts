import api from './api';
import type { Booking, CreateBookingRequest } from '../types';

export const bookingService = {
  async create(request: CreateBookingRequest): Promise<Booking> {
    const { data } = await api.post('/bookings', request);
    return data;
  },

  async getById(id: string): Promise<Booking> {
    const { data } = await api.get(`/bookings/${id}`);
    return data;
  },

  async list(params?: { email?: string; status?: string; date?: string; limit?: number }): Promise<{
    bookings: Booking[];
    count: number;
    nextToken?: string;
  }> {
    const { data } = await api.get('/bookings', { params });
    return data;
  },

  async updateStatus(id: string, status: string): Promise<Booking> {
    const { data } = await api.patch(`/bookings/${id}/status`, { status });
    return data;
  },

  async cancel(id: string, reason?: string): Promise<Booking> {
    const { data } = await api.post(`/bookings/${id}/cancel`, { reason });
    return data;
  },
};
