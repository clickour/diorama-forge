/** 對照用道具：不鏽鋼工作檯，顏色全部來自共用風格檔產生的主題。 */

import { defineAsset } from '@core';
import { Frame3, Solid, Stage, vec3 } from '@core/volume';
import { CAMERA, VOLUMES } from '../theme';

export const steelTable = defineAsset({
  width: 192,
  height: 176,
  scale: 2,
  directions: 8,
  pivot: { x: 96, y: 124 },
  data: { role: 'prop' },
  render({ ctx, facing = Math.PI / 2 }) {
    const cam = CAMERA.at({ x: 96, y: 124 });
    const stage = new Stage(cam);
    const frame = Frame3.facing(vec3(0, 0, 0), facing);
    const table = stage.object();
    table.add(Solid.box(frame, 44, 92, 8), VOLUMES.red);
    table.add(Solid.box(frame.moved(0, 0, 8), 42, 90, 24), VOLUMES.steel);
    table.add(Solid.box(frame.moved(0, 0, 32), 47, 94, 3), VOLUMES.steelBright);
    table.add(Solid.box(frame.moved(4, -26, 35), 16, 22, 12), VOLUMES.woodRed);
    table.add(Solid.box(frame.moved(-6, 22, 35), 12, 18, 7), VOLUMES.cream);
    stage.draw(ctx);
  },
});
