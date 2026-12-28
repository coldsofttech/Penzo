import { TYPE_ICONS } from '../../shared/accountIcons.js';
import { ACCOUNT_TYPES } from '../accounts/types.js';

// Cash needs no bank; the null character keeps this apart from any bank's name. The money
// figures by bank come with the same key.
const CASH = '\0cash';
const CASH_LABEL = ACCOUNT_TYPES.find(({ value }) => value === 'cash').label;

/** What an account is grouped under by bank: its bank, else cash on its own, else none. */
export const bankKey = (account) => account.institution || (account.type === 'cash' ? CASH : '');

export const bankName = (key) => (key === CASH ? CASH_LABEL : key || 'No bank or company');

export const bankIcon = (key) => (key === CASH ? TYPE_ICONS.get('cash') : 'bank');
