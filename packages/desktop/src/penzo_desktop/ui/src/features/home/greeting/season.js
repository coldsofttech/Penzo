const SOUTHERN_ZONES =
  /^(Australia|Antarctica|America\/Argentina)\/|^Pacific\/(Auckland|Chatham|Fiji)$|^America\/(Asuncion|Buenos_Aires|La_Paz|Lima|Montevideo|Santiago|Sao_Paulo)$|^Africa\/(Gaborone|Harare|Johannesburg|Luanda|Lusaka|Maputo|Maseru|Mbabane|Windhoek)$|^Indian\/(Antananarivo|Mauritius|Reunion)$/;
const NORTHERN_SEASONS = ['winter', 'spring', 'summer', 'autumn'];

export function timeOfDay(date) {
  const hour = date.getHours();
  if (hour >= 5 && hour < 12) return 'morning';
  if (hour >= 12 && hour < 17) return 'afternoon';
  if (hour >= 17 && hour < 21) return 'evening';
  return 'night';
}

/** The meteorological season, reversed for time zones south of the equator. */
export function seasonOf(date, timeZone = '') {
  const shift = SOUTHERN_ZONES.test(timeZone) ? 2 : 0;
  const quarter = Math.floor(((date.getMonth() + 1) % 12) / 3);
  return NORTHERN_SEASONS[(quarter + shift) % 4];
}
