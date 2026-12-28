import { describe, expect, it } from 'vitest';
import { categoryParts } from './categoryParts.js';

const partsOf = categoryParts([
  { id: 'food', name: 'Food', icon: 'basket' },
  { id: 'out', name: 'Eating out', parent_id: 'food', icon: 'cup' },
]);

describe('categoryParts', () => {
  it('splits a subcategory from its category', () => {
    expect(partsOf({ category_id: 'out' })).toMatchObject({ name: 'Food', sub: 'Eating out' });
  });

  it('leaves the subcategory empty for a top category', () => {
    expect(partsOf({ category_id: 'food' })).toMatchObject({ name: 'Food', sub: '' });
  });

  it('splits the name of a category it cannot list', () => {
    expect(partsOf({ category_id: 'x', category_name: 'Other / Misc' })).toMatchObject({
      name: 'Other',
      sub: 'Misc',
    });
  });
});
