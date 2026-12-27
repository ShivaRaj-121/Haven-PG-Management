import React from 'react';
import { useWorkspace } from '../../workspace';
import { PageHeading } from '../../components/Elements';
import { ManagementOnly } from './ManagementOnly';
import { MembersList } from './MembersList';

export function TeamPage() {
  const { session, data } = useWorkspace();
  return <ManagementOnly><PageHeading title="Property team" subtitle={session.user.role === 'owner' ? 'Add or edit managers and cooks.' : 'Add or edit cooks.'} />
    {session.user.role === 'owner' && <MembersList kind="managers" people={data.managers} title="PG managers" />}
    <MembersList kind="cooks" people={data.cooks} title="Cooks" /></ManagementOnly>;
}
