import { request } from '../core/index.js';

const FEED = '/api/v1/feed';

// What the last check or install found, so it can be shown again without going online.
let found = null;
const listeners = new Set();

const keep = (feed) => {
  found = feed;
  listeners.forEach((listener) => listener());
  return feed;
};

export const foundFeed = () => found;
export const subscribeFeed = (listener) => {
  listeners.add(listener);
  return () => listeners.delete(listener);
};

export const getFeed = () => request(FEED);
export const setFeedAutoCheck = (enabled) =>
  request(`${FEED}/settings`, 'PUT', { auto_check: enabled });
export const checkFeed = () => request(`${FEED}/check`, 'POST').then(keep);
export const installFeed = () => request(`${FEED}/install`, 'POST').then(keep);
