import { useCallback } from 'react';
import { getRailExpanded, setRailExpanded } from '../api/core/index.js';
import { usePreference } from './usePreference.js';

const CHOICES = [false, true];

/**
 * Whether the left menu shows names beside its icons.
 *
 * @param {string | null} profile
 * @returns {[boolean, () => void]} Whether it is expanded and a function that switches it.
 */
export function useRail(profile) {
  const [expanded, choose] = usePreference(getRailExpanded, setRailExpanded, CHOICES, profile);
  const toggle = useCallback(() => choose(!expanded), [choose, expanded]);
  return [expanded, toggle];
}
