import { useThree } from '@react-three/fiber';
import { useLayoutEffect } from 'react';
import { useVideoFrame } from '../FrameContext';
import { cameraAt } from './camera';

export function CameraRig() {
  const frame = useVideoFrame();
  const camera = useThree((s) => s.camera);
  useLayoutEffect(() => {
    const { position, target } = cameraAt(frame);
    camera.position.set(position[0], position[1], position[2]);
    camera.lookAt(target[0], target[1], target[2]);
    camera.updateMatrixWorld();
  }, [frame, camera]);
  return null;
}
