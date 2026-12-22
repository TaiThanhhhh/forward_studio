// Vòng 25 — "Measured Cinema": thứ cảnh `stage` cần để quay như phim ban đêm mà vẫn ĐO được.
//   bối cảnh thật:   apartmentNight (mặt tiền chung cư nhiều tầng, cửa sổ có phòng thật bên trong nhờ interior mapping,
//                    ban công, cục nóng, mái hiên, phòng khám tầng trệt có phòng 3D thật sau kính) · rainStreet (phố mưa +
//                    tầng mây) — cả hai có phố ướt, đèn natri (SpotLight + nón sáng), cây, thành phố xa, trăng.
//   nhân vật/vật:    feline (mèo tỉ lệ thật, hai nửa thân xoay lệch pha → phản xạ lật mình, dáng dù, co chân tiếp đất)
//                    raindrop (hình theo đường kính: cầu → đáy dẹt → túi "dù" → vỡ) · hand (bàn tay ngửa)
//   dữ liệu ánh sáng: lightlabel (chữ mảnh + đường dẫn bám vật, viết ra dần) · ruler (thước vạch đúng tỉ lệ) · band (dải
//                    bất định A2) · arc (đường nét đứt — ngã ba dự đoán A6)
//   chất liệu sự thật: ghostify (myth/hypothesis = ma kính phát sáng mép; disputed = nét đứt nhấp nháy) · marey (bóng mờ)
// Tất định tuyệt đối: không Math.random, không đồng hồ — mọi "ngẫu nhiên" là hsh(i, seed).
import { buildLocation } from './locations.js';
import { apartmentNight, rainStreet } from './cinema/sets.js';
export { hsh, isCinema, pmat } from './cinema/kit.js';
export { facade, street, skyline, rainField, cloudDeck, apartmentNight, rainStreet } from './cinema/sets.js';
export { feline, raindrop, hailstone, hand } from './cinema/subjects.js';
export { lightlabel, vectorArrow, ruler, band, arc, ghostTick, ghostify, mareyify, fallDist, fallSpeed, fallTime } from './cinema/info.js';

export function nightInterior(ctx, presetName = 'workshop', o = {}) {
  const res = buildLocation(ctx, presetName, o);
  return { ...res, info: { ...(res.info || {}), preset: presetName } };
}

export const SET_BUILDERS = {
  apartment_night: apartmentNight,
  rain_street: rainStreet,
  fire_station: (ctx, o) => nightInterior(ctx, 'fire_station', o),
  workshop: (ctx, o) => nightInterior(ctx, 'workshop', o),
  meeting_room: (ctx, o) => nightInterior(ctx, 'meeting_room', o),
  newsroom: (ctx, o) => nightInterior(ctx, 'newsroom', o),
  garage: (ctx, o) => nightInterior(ctx, 'garage', o),
};
