"use client";
import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { ReviewCenter } from "@/components/dashboard/review-center";
import { DisclaimerBanner } from "@/components/marketing/section-heading";
import { ASSESSMENT_DISCLAIMER } from "@/lib/utils";

export default function TherapistReview() {
  return (
    <div>
      <PageIntro
        title="Assessment review center"
        description="Review submitted screenings and release reports to patients."
      />
      <div className="mb-6">
        <DisclaimerBanner text={ASSESSMENT_DISCLAIMER} />
      </div>
      <ReviewCenter />
    </div>
  );
}
