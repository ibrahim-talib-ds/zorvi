import type { Metadata } from "next";
import { Homepage } from "@/components/home/Homepage";

export const metadata: Metadata = {
  title: "Learn. Create. Launch.",
  description:
    "Explore ibrant: a connected digital platform for learning technology, developing practical skills, and discovering useful digital products and resources.",
  alternates: { canonical: "/" },
  openGraph: {
    title: "ibrant — Learn. Create. Launch.",
    description:
      "Learn technology, develop practical skills, and discover useful digital resources with ibrant.",
    url: "https://ibrant.vercel.app",
    siteName: "ibrant",
    type: "website",
  },
};

export default function HomePage() {
  return <Homepage />;
}
