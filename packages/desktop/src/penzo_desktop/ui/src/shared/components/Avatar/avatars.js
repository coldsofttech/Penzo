// value: [Bootstrap icon, label]. The values are those of `penzo.family.profiles.Avatar`.
export const AVATARS = new Map([
  ['bug', ['bug', 'Bug']],
  ['bird', ['feather', 'Bird']],
  ['piggy_bank', ['piggy-bank', 'Piggy bank']],
  ['car', ['car-front', 'Car']],
  ['bicycle', ['bicycle', 'Bicycle']],
  ['scooter', ['scooter', 'Scooter']],
  ['train', ['train-front', 'Train']],
  ['airplane', ['airplane', 'Airplane']],
  ['rocket', ['rocket-takeoff', 'Rocket']],
  ['tree', ['tree', 'Tree']],
  ['flower', ['flower1', 'Flower']],
  ['sun', ['sun', 'Sun']],
  ['moon', ['moon-stars', 'Moon']],
  ['snowflake', ['snow', 'Snowflake']],
  ['controller', ['controller', 'Games']],
  ['music', ['music-note-beamed', 'Music']],
  ['palette', ['palette', 'Art']],
  ['book', ['book', 'Books']],
  ['trophy', ['trophy', 'Sport']],
  ['star', ['star', 'Star']],
]);

/** The icon and label of an avatar, or a plain person for one that is not known. */
export const avatarDetails = (name) => AVATARS.get(name) ?? ['person', 'Avatar'];
