"use client";
import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { ReviewCenter } from "@/components/dashboard/review-center";
import { DisclaimerBanner } from "@/components/marketing/section-heading";
import { ASSESSMENT_DISCLAIMER } from "@/lib/utils";

export default function AdminReview() {
  return (
    <div>
      <PageIntro
        title="Assessment review center"
        description="Review, approve, and release patient screenings. Nothing is shown to patients until approved."
      />
      <div className="mb-6">
        <DisclaimerBanner text={ASSESSMENT_DISCLAIMER} />
      </div>
      <ReviewCenter />
    </div>
  );
}
