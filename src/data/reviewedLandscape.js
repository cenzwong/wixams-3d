// Only source-reviewed geometry may be shown as private landscape.
export const isReviewedGarden = garden => garden?.reviewStatus === 'indicative';
export const isReviewedBoundary = fence => fence?.reviewStatus === 'indicative';
