import { ArrowLeft, Compass, HeartPulse } from "lucide-react";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-background px-4 py-12 text-foreground">
      <div className="mb-6 flex items-center gap-2.5">
        <div className="med-gradient flex h-10 w-10 items-center justify-center rounded-xl text-white">
          <HeartPulse className="h-5 w-5" aria-hidden="true" />
        </div>
        <span className="text-lg font-extrabold tracking-tight">MedRisk AI</span>
      </div>

      <Card className="w-full max-w-md text-center">
        <CardContent className="space-y-4 pt-8 pb-8">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-accent text-accent-foreground">
            <Compass className="h-7 w-7" aria-hidden="true" />
          </div>
          <p className="text-xs font-bold uppercase tracking-widest text-primary">
            Error 404
          </p>
          <h1 className="text-2xl font-extrabold tracking-tight">Page not found</h1>
          <p className="text-sm text-muted-foreground">
            The screening page you requested doesn&apos;t exist or may have moved.
          </p>
          <div className="flex flex-wrap justify-center gap-2 pt-2">
            <Link to="/dashboard" className={buttonVariants({ variant: "gradient" })}>
              <ArrowLeft className="h-4 w-4" aria-hidden="true" />
              <span>Go to Dashboard</span>
            </Link>
            <Link to="/" className={buttonVariants({ variant: "outline" })}>
              Back to Home
            </Link>
          </div>
        </CardContent>
      </Card>

      <div className="mt-8 w-full max-w-md">
        <DisclaimerBanner compact />
      </div>
    </div>
  );
}

export default NotFoundPage;
