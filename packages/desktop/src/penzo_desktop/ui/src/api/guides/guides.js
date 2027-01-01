import { request } from '../core/api.js';

const GUIDES = '/api/v1/guides';

export const listGuides = () => request(GUIDES);
export const guideImageUrl = (source, name) =>
  `${GUIDES}/${encodeURIComponent(source)}/images/${encodeURIComponent(name)}`;
