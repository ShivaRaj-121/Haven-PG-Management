import React, { createContext, useContext } from 'react';
export const WorkspaceContext = createContext(null);
export const useWorkspace = () => useContext(WorkspaceContext);
