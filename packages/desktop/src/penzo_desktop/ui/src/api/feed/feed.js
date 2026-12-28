import { request } from '../core/index.js';

const FEED = '/api/v1/feed';

export const getFeed = () => request(FEED);
export const setFeedAutoCheck = (enabled) =>
  request(`${FEED}/settings`, 'PUT', { auto_check: enabled });
export const checkFeed = () => request(`${FEED}/check`, 'POST');
export const installFeed = () => request(`${FEED}/install`, 'POST');
