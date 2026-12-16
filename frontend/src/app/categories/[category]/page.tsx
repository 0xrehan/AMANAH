import Link from "next/link";
import { notFound } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  BriefcaseBusiness,
  GraduationCap,
  HandHeart,
} from "lucide-react";

const categories = {
  education: {
    title: "Education",
    subtitle: "Learn, teach and grow together.",
    description:
      "Discover learning opportunities, connect with tutors and share educational resources with the Ummah.",
    activities: [
      "Find a tutor or mentor",
      "Offer free educational guidance",
      "Share study materials and resources",
      "Connect with fellow learners",
    ],
    icon: GraduationCap,
  },
  career: {
    title: "Career & Skills",
    subtitle: "Build skills. Open opportunities.",
    description:
      "Connect with professionals, discover opportunities and share your skills to help others grow.",
    activities: [
      "Discover career opportunities",
      "Find professional mentors",
      "Share your skills and experience",
      "Support others in their careers",
    ],
    icon: BriefcaseBusiness,
  },
  community: {
    title: "Community Support",
    subtitle: "Together, we can make a difference.",
    description:
      "Find ways to support people, volunteer your time and help community members facing everyday challenges.",
    activities: [
      "Request community assistance",
      "Volunteer your time",
      "Offer practical support",
      "Connect with people who need help",
    ],
    icon: HandHeart,
  },
  knowledge: {
    title: "Knowledge",
    subtitle: "Share knowledge. Spread goodness.",
    description:
      "Exchange useful information, learning resources and beneficial knowledge with the community.",
    activities: [
      "Share useful learning resources",
      "Discover educational materials",
      "Exchange knowledge and experiences",
      "Learn from community members",
    ],
    icon: BookOpen,
  },
};

export async function generateStaticParams() {
  return Object.keys(categories).map((category) => ({
    category,
  }));
}

export default async function CategoryPage({
  params,
}: {
  params: Promise<{ category: string }>;
}) {
  const { category } = await params;
  const data = categories[category as keyof typeof categories];

  if (!data) notFound();

  const Icon = data.icon;

  return (
    <main className="min-h-screen bg-[#fafbf7] px-5 py-12 sm:px-8">
      <div className="mx-auto max-w-5xl">
        <Link
          href="/#categories"
          className="inline-flex items-center gap-2 text-sm font-semibold text-[#387253] hover:text-[#b18b4e]"
        >
          <ArrowLeft size={17} />
          Back to Explore AMANAH
        </Link>

        <section className="mt-12 rounded-3xl border border-[#e6ece4] bg-white p-8 sm:p-12">
          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-50 text-[#174b39]">
            <Icon size={32} />
          </div>

          <p className="mt-8 text-xs font-bold tracking-[0.2em] text-[#ad8b51]">
            EXPLORE AMANAH
          </p>

          <h1 className="mt-4 text-4xl font-semibold tracking-tight text-[#174b39] sm:text-5xl">
            {data.title}
          </h1>

          <h2 className="mt-4 text-xl font-medium text-[#387253]">
            {data.subtitle}
          </h2>

          <p className="mt-5 max-w-2xl leading-8 text-[#718076]">
            {data.description}
          </p>

          <div className="mt-12">
            <h3 className="text-xl font-semibold text-[#214b38]">
              What you can do
            </h3>

            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              {data.activities.map((activity) => (
                <div
                  key={activity}
                  className="flex items-center gap-3 rounded-2xl border border-[#e6ece4] p-5 text-sm font-medium text-[#456452]"
                >
                  <span className="text-[#43805b]">✓</span>
                  {activity}
                </div>
              ))}
            </div>
          </div>

          <div className="mt-12 rounded-2xl bg-[#f0f4ed] p-6">
            <h3 className="text-lg font-semibold text-[#174b39]">
              Be part of the community.
            </h3>
            <p className="mt-2 text-sm leading-6 text-[#718076]">
              Join AMANAH and contribute your knowledge, skills and kindness.
            </p>

            <Link
              href="/register"
              className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#174b39] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#28634c]"
            >
              Become a member <ArrowRight size={17} />
            </Link>
          </div>
        </section>
      </div>
    </main>
  );
}
