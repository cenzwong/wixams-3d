// Private outlines are visible only after source and clearance review.
export const reviewedGardens = (features = []) =>
  features.filter(g => g.reviewStatus === 'indicative');

export const reviewedBoundaries = (features = []) =>
  features.filter(f => f.reviewStatus === 'indicative');
