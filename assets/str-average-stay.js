'use strict';

const averageStayForm = document.querySelector('#str-average-stay-form');

averageStayForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const result = document.querySelector('#str-average-stay-result');
    const stays = Number(averageStayForm.elements['customer-uses'].value);
    const days = Number(averageStayForm.elements['occupied-days'].value);
    if (days < stays) {
        result.textContent = 'Check the totals. Every customer use needs at least one day in this worksheet.';
        return;
    }
    const average = days / stays;
    const displayAverage = new Intl.NumberFormat('en-US', { maximumFractionDigits: 4 }).format(average);
    const threshold = days <= 7 * stays ? 'at or below' : 'above';
    result.textContent = `Average customer use is approximately ${displayAverage} days, ${threshold} seven days before rounding. Review which uses belong in the calculation and evaluate material participation separately.`;
});
