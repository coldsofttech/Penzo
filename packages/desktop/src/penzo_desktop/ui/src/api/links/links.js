import { request } from '../core/index.js';

const TRANSACTIONS = '/api/v1/transactions';
const SUGGESTIONS = `${TRANSACTIONS}/transfer-suggestions`;
const one = (id) => `${TRANSACTIONS}/${encodeURIComponent(id)}`;
const pair = ({ out_id, in_id }) => ({ out_id, in_id });

export const getTransferSuggestions = () => request(SUGGESTIONS);
export const setTransferDays = (days) => request(`${SUGGESTIONS}/days`, 'PUT', { days });
export const confirmTransfer = (suggestion) =>
  request(`${SUGGESTIONS}/confirm`, 'POST', pair(suggestion));
export const dismissTransfer = (suggestion) =>
  request(`${SUGGESTIONS}/dismiss`, 'POST', pair(suggestion));
export const getRefundCandidates = (id, search) =>
  request(`${one(id)}/refund-candidates?${new URLSearchParams(search ? { search } : {})}`);
export const getNewRefundCandidates = ({ search, ...refund }) =>
  request(
    `${TRANSACTIONS}/refund-candidates?${new URLSearchParams(search ? { ...refund, search } : refund)}`,
  );
export const getRefunds = (id) => request(`${one(id)}/refunds`);
export const linkRefund = (id, paymentId) =>
  request(`${one(id)}/refund`, 'PUT', { payment_id: paymentId });
export const unlinkRefund = (id) => request(`${one(id)}/refund`, 'DELETE');
