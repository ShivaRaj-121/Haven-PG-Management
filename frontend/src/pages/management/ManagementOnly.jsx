import React from 'react';
import { Navigate } from 'react-router-dom';
import { useWorkspace } from '../../workspace';
import { isManagement } from './managementConfig';

export function ManagementOnly({ children }) {
  const { session } = useWorkspace();
  return isManagement(session.user.role) ? children : <Navigate to="/404" replace />;
}
