import React from 'react';
import { useWorkspace } from '../../workspace';
import { PageHeading } from '../../components/Elements';
import { ManagementOnly } from './ManagementOnly';
import { MembersList } from './MembersList';

export function ResidentsPage() {
  const { data } = useWorkspace();
  return <ManagementOnly><PageHeading title="Residents" subtitle="Resident profiles and contact details." /><MembersList kind="residents" people={data.residents} title="Resident directory" /></ManagementOnly>;
}
