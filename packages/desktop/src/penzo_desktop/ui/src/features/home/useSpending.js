import { useEffect, useState } from 'react';
import { categoriesApi } from '../../api/categories/index.js';
import { getSpending } from '../../api/transactions/index.js';
import { periodFilters } from '../transactions/periods.js';

/** Each category's icon by its id. Without them the list still reads. */
export function useCategoryIcons() {
  const [icons, setIcons] = useState(() => new Map());
  useEffect(() => {
    let current = true;
    categoriesApi.list().then(
      (categories) => current && setIcons(new Map(categories.map((each) => [each.id, each.icon]))),
      () => {},
    );
    return () => {
      current = false;
    };
  }, []);
  return icons;
}

/** The spending rows for a period, within one category if given: null while loading. */
export function useSpending(period, categoryId, everyone) {
  const asked = `${period} ${categoryId ?? ''} ${everyone}`;
  const [answer, setAnswer] = useState({ asked: null, rows: null, error: '' });
  useEffect(() => {
    let current = true;
    getSpending({ ...periodFilters(period), category_id: categoryId, everyone }).then(
      (rows) => current && setAnswer({ asked, rows, error: '' }),
      (failed) => current && setAnswer({ asked, rows: null, error: failed.message }),
    );
    return () => {
      current = false;
    };
  }, [asked, period, categoryId, everyone]);
  return answer.asked === asked ? answer : { rows: null, error: '' };
}
