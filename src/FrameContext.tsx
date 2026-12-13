import { createContext, useContext } from 'react';

/** Frame atual do vídeo. Tudo o que anima lê daqui. */
export const FrameContext = createContext(0);

export const useVideoFrame = () => useContext(FrameContext);
