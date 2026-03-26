import api from './api';
import type { PriceBreakdown, PriceCalculationRequest, PricingConfig } from '../types';

export const pricingService = {
  async calculate(request: PriceCalculationRequest): Promise<PriceBreakdown> {
    const { data } = await api.post('/pricing/calculate', request);
    return data;
  },

  async getConfig(): Promise<PricingConfig> {
    const { data } = await api.get('/pricing/config');
    return data;
  },

  async updateConfig(config: PricingConfig): Promise<PricingConfig> {
    const { data } = await api.put('/pricing/config', config);
    return data;
  },
};
