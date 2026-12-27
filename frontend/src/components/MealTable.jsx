import React from 'react';
import { Pencil } from 'lucide-react';

export const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
export const slots = ['breakfast', 'lunch', 'dinner'];

export function MealTable({ meals, onEdit }) {
  if (!meals.length) return <p className="help-text">No meals have been published yet.</p>;
  return <div className="meal-table" aria-label="Weekly food schedule">
    <div className="meal-table-head"><span>Day</span>{slots.map(slot => <span key={slot}>{slot}</span>)}</div>
    {days.map((day, index) => <div className="meal-table-row" key={day}><strong>{day}</strong>{slots.map(slot => {
      const meal = meals.find(item => item.weekday === index && item.slot === slot);
      return <div key={slot} className="meal-cell"><small>{slot}</small><span>{meal?.food || 'No meal set'}</span>
        {onEdit && meal && <button className="icon-button" aria-label={`Edit ${day} ${slot}`} onClick={() => onEdit(meal)}><Pencil size={15} /></button>}
      </div>;
    })}</div>)}
  </div>;
}
