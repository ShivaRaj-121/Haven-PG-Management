import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { Plus, Pencil, ArrowRight, ArrowLeftRight, Bell, Check, MapPin } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, EmptyState, FormDialog, Status, dateLabel } from '../../components/Elements';

export function NotFoundPage() {
  return <div className="not-found"><MapPin size={36} /><span>404</span><h1>Page not found</h1><p>The page may have moved or you may not have access to it.</p>
    <Link to="/" className="button primary">Back to overview <ArrowRight size={17} /></Link></div>;
}
