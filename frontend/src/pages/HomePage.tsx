import { Link } from 'react-router-dom';

const HERO_IMAGE = '/images/attractions/background.jpg';

const REGION_IMAGES: Record<string, string> = {
  'City Bowl': '/images/attractions/bookap.jpeg',
  'Atlantic Seaboard': '/images/attractions/campsBay.jpeg',
  'Cape Peninsula': '/images/attractions/chapmans.jpeg',
  Winelands: '/images/attractions/signal-hill.jpeg',
  'False Bay': '/images/attractions/boulders.jpeg',
};

const REGION_DESCRIPTIONS: Record<string, string> = {
  'City Bowl': 'Table Mountain, V&A Waterfront & vibrant city life',
  'Atlantic Seaboard': 'Camps Bay, Clifton & stunning coastal drives',
  'Cape Peninsula': 'Cape Point, Chapman\'s Peak & dramatic cliffs',
  Winelands: 'Stellenbosch, Franschhoek & world-class estates',
  'False Bay': 'Simon\'s Town, Boulders Beach & African penguins',
};

const DESTINATIONS = [
  {
    name: 'Victoria Falls',
    tagline: 'The Smoke That Thunders',
    description:
      'Witness one of the Seven Natural Wonders of the World. The mighty Zambezi River plunges over 100 metres into the Batoka Gorge, creating a spectacle of mist and rainbows visible from kilometres away.',
    image:
      'https://images.unsplash.com/photo-1636291549333-1f52cbd09393?w=1600&h=900&fit=crop&q=80',
  },
  {
    name: 'Orange River',
    tagline: "South Africa's Longest River Adventure",
    description:
      'Journey along the Blyde River Canyon and explore South Africa\'s most breathtaking river landscapes. Towering cliffs, lush gorges, and panoramic vistas await at every turn.',
    image:
      'https://images.unsplash.com/photo-1567097957353-cad2ca7ae955?w=1600&h=900&fit=crop&q=80',
  },
  {
    name: 'Kruger National Park',
    tagline: 'Where the Big Five Roam',
    description:
      'Embark on an unforgettable safari through nearly two million hectares of untamed African wilderness. Encounter elephants, lions, leopards, rhinos, and buffalo in their natural habitat.',
    image:
      'https://images.unsplash.com/photo-1760720221487-5a8b332a2078?w=1600&h=900&fit=crop&q=80',
  },
];

const FLEET = [
  {
    name: 'Hyundai H1',
    tagline: 'Spacious interior with front & rear air-conditioning',
    passengers: '7+',
    badge: 'Large luggage capacity',
    features: ['Spacious interior', 'Front & rear air-conditioning', 'Comfortable for long rides'],
    image: '/images/fleet/hyundai-h1.webp',
  },
  {
    name: 'Mercedes-Benz C-Class',
    tagline: 'Premium sedan for private tours',
    passengers: '3',
    badge: 'Premium',
    features: ['High comfort level', 'Ideal for private tours', 'Premium sedan experience'],
    image: '/images/fleet/mercedes-c-class.jpeg',
  },
  {
    name: 'Honda BR-V',
    tagline: 'Comfortable seating with good luggage space',
    passengers: '5+',
    badge: null,
    features: ['Comfortable seating', 'Good luggage space', 'Suitable for small group travel'],
    image: '/images/fleet/honda-brv.png',
  },
  {
    name: 'Toyota Rumion',
    tagline: 'Comfortable ride for families or small groups',
    passengers: '5+',
    badge: 'Family friendly',
    features: ['Comfortable ride', 'Ample luggage space', 'Suitable for families or small groups'],
    image: '/images/fleet/toyota-rumion.avif',
  },
  {
    name: 'Fiat 500',
    tagline: 'Compact and perfect for solo travel',
    passengers: '1',
    badge: 'Solo travel',
    features: ['Compact', 'Perfect for solo travel', 'Fits a small suitcase'],
    image: '/images/fleet/fiat-500.avif',
  },
  {
    name: 'Kia Picanto',
    tagline: 'Comfortable compact option for short trips',
    passengers: '2',
    badge: null,
    features: ['Comfortable compact option', 'Ideal for short trips', 'Best for small luggage'],
    image: '/images/fleet/kia-picanto.png',
  },
  {
    name: 'Hyundai Staria',
    tagline: 'Very spacious, designed for comfort and group travel',
    passengers: '8',
    badge: 'Excellent luggage capacity',
    features: ['Very spacious', 'Excellent luggage capacity', 'Designed for comfort and group travel'],
    image: '/images/fleet/hyundai-staria.webp',
  },
];

const headingFont: React.CSSProperties = {
  fontFamily: "'Playfair Display', Georgia, serif",
};

export default function HomePage() {
  return (
    <div>
      {/* ─── Hero ─── */}
      <section className="relative min-h-[85vh] flex items-center justify-center text-white overflow-hidden">
        <div
          className="absolute inset-0 bg-cover bg-center bg-fixed"
          style={{ backgroundImage: `url(${HERO_IMAGE})` }}
        />
        <div className="absolute inset-0 bg-black/30" />
        <div className="relative max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1
            className="text-5xl md:text-7xl font-bold tracking-tight"
            style={{ ...headingFont, textShadow: '0 2px 20px rgba(0,0,0,0.4)' }}
          >
            Travel is Finding
          </h1>
          <p
            className="mt-4 text-lg md:text-xl text-white/60 tracking-widest uppercase"
            style={{ textShadow: '0 1px 8px rgba(0,0,0,0.3)' }}
          >
            JC Shuttle Services
          </p>
          <p
            className="mt-4 text-lg md:text-xl text-white/90 max-w-2xl mx-auto tracking-wide"
            style={{ textShadow: '0 1px 8px rgba(0,0,0,0.3)' }}
          >
            Private tours tailored to you — from Cape Town's coastline to the
            thundering Victoria Falls, explore Africa your way.
          </p>
          <div className="mt-10 flex flex-col sm:flex-row justify-center gap-4">
            <Link
              to="/book"
              className="bg-white text-[#0A6FB3] px-10 py-4 rounded-full font-semibold hover:bg-[#E8F4FC] transition shadow-lg text-lg"
            >
              Book a Tour
            </Link>
            <Link
              to="/attractions"
              className="border-2 border-white px-10 py-4 rounded-full font-semibold hover:bg-white/10 transition text-lg"
            >
              Browse Attractions
            </Link>
          </div>
        </div>
      </section>

      {/* ─── Why Choose Us ─── */}
      <section className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-gray-500 tracking-widest uppercase text-sm font-medium">
            Why Travel With Us
          </p>
          <h2
            className="mt-3 text-3xl md:text-4xl font-bold text-gray-900"
            style={headingFont}
          >
            Your Journey, Perfected
          </h2>
          <div className="mt-14 grid md:grid-cols-3 gap-10">
            {[
              {
                title: 'Private Vehicle',
                desc: 'From the compact Fiat 500 to the spacious Hyundai Staria — choose from our fleet of 7 vehicles with a professional driver.',
                icon: (
                  <svg className="w-10 h-10 text-[#0A6FB3]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 18.75a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h6m-9 0H3.375a1.125 1.125 0 0 1-1.125-1.125V14.25m17.25 4.5a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0H21M3.375 14.25h17.25M3.375 14.25V6.375c0-.621.504-1.125 1.125-1.125h9.75c.621 0 1.125.504 1.125 1.125v1.5m0 0h2.25l2.625 3.75M15.375 7.875v6.375" />
                  </svg>
                ),
              },
              {
                title: 'Custom Itinerary',
                desc: 'Pick your destinations, set your pace, and build the perfect day out. No rigid schedules, no crowds.',
                icon: (
                  <svg className="w-10 h-10 text-[#0A6FB3]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
                    <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0Z" />
                  </svg>
                ),
              },
              {
                title: 'Personal Service',
                desc: 'We discuss your trip and pricing directly via WhatsApp — no hidden fees, just an honest conversation.',
                icon: (
                  <svg className="w-10 h-10 text-[#0A6FB3]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a5.969 5.969 0 0 1-.474-.065 4.48 4.48 0 0 0 .978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />
                  </svg>
                ),
              },
            ].map((f) => (
              <div
                key={f.title}
                className="rounded-xl p-8 bg-white border border-gray-100 shadow-sm hover:shadow-lg hover:-translate-y-1 transition-all duration-300"
              >
                <div className="flex justify-center mb-5">{f.icon}</div>
                <h3 className="text-lg font-semibold text-gray-900">{f.title}</h3>
                <p className="mt-3 text-gray-600 leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ─── Featured Destinations ─── */}
      <section className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <p className="text-gray-500 tracking-widest uppercase text-sm font-medium">
              Beyond Cape Town
            </p>
            <h2
              className="mt-3 text-3xl md:text-4xl font-bold text-gray-900"
              style={headingFont}
            >
              Featured Destinations
            </h2>
          </div>

          <div className="space-y-16">
            {DESTINATIONS.map((dest, i) => {
              const imageLeft = i % 2 === 0;
              return (
                <div
                  key={dest.name}
                  className={`flex flex-col ${imageLeft ? 'md:flex-row' : 'md:flex-row-reverse'} gap-8 items-center`}
                >
                  <div className="md:w-[60%] w-full">
                    <img
                      src={dest.image}
                      alt={dest.name}
                      className="w-full aspect-[16/10] object-cover rounded-xl shadow-lg"
                      loading="lazy"
                    />
                  </div>
                  <div className="md:w-[40%] w-full space-y-4">
                    <p className="text-[#0A6FB3] tracking-widest uppercase text-sm font-medium">
                      {dest.tagline}
                    </p>
                    <h3
                      className="text-2xl md:text-3xl font-bold text-gray-900"
                      style={headingFont}
                    >
                      {dest.name}
                    </h3>
                    <p className="text-gray-600 leading-relaxed">{dest.description}</p>
                    <Link
                      to="/book"
                      className="inline-flex items-center text-[#0A6FB3] font-semibold hover:underline group"
                    >
                      Explore
                      <svg
                        className="ml-2 w-4 h-4 group-hover:translate-x-1 transition-transform"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth={2}
                      >
                        <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                      </svg>
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ─── Our Fleet ─── */}
      <section className="py-24 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-gray-500 tracking-widest uppercase text-sm font-medium">
            Travel in Comfort
          </p>
          <h2
            className="mt-3 text-3xl md:text-4xl font-bold text-gray-900"
            style={headingFont}
          >
            Our Fleet
          </h2>
          <div className="mt-14 grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
            {FLEET.map((v) => (
              <div
                key={v.name}
                className="bg-white rounded-xl shadow hover:shadow-lg hover:-translate-y-1 transition-all duration-300 overflow-hidden text-left"
              >
                <div className="w-full h-48 bg-gray-100 flex items-center justify-center overflow-hidden">
                  <img
                    src={v.image}
                    alt={v.name}
                    className="w-full h-full object-contain"
                    loading="lazy"
                  />
                </div>
                <div className="p-5">
                  <h3 className="text-lg font-bold text-gray-900">{v.name}</h3>
                  <p className="mt-1 text-gray-600 text-sm">{v.tagline}</p>
                  <div className="mt-4 flex items-center gap-2 flex-wrap">
                    <span className="inline-flex items-center gap-1 text-xs font-medium bg-[#E8F4FC] text-[#085A92] px-3 py-1 rounded-full">
                      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0ZM4.501 20.118a7.5 7.5 0 0 1 14.998 0" />
                      </svg>
                      {v.passengers} {Number(v.passengers) === 1 ? 'passenger' : 'passengers'}
                    </span>
                    {v.badge && (
                      <span className="inline-flex items-center text-xs font-medium bg-amber-50 text-amber-700 px-3 py-1 rounded-full">
                        {v.badge}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ─── Explore Cape Town Regions ─── */}
      <section className="bg-white py-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-gray-500 tracking-widest uppercase text-sm font-medium">
            The Mother City
          </p>
          <h2
            className="mt-3 text-3xl md:text-4xl font-bold text-gray-900"
            style={headingFont}
          >
            Explore Cape Town Regions
          </h2>
          <div className="mt-12 grid grid-cols-2 md:grid-cols-5 gap-4">
            {['City Bowl', 'Atlantic Seaboard', 'Cape Peninsula', 'Winelands', 'False Bay'].map(
              (region) => (
                <Link
                  key={region}
                  to={`/attractions?region=${region.toUpperCase().replace(/ /g, '_')}`}
                  className="group relative rounded-xl overflow-hidden shadow hover:shadow-lg transition h-52"
                >
                  <img
                    src={REGION_IMAGES[region]}
                    alt={region}
                    className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition duration-500"
                    loading="lazy"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/20 to-transparent" />
                  <div className="absolute bottom-0 left-0 right-0 p-4">
                    <p className="font-semibold text-white text-sm">{region}</p>
                    <p className="text-white/80 text-xs mt-1">
                      {REGION_DESCRIPTIONS[region]}
                    </p>
                  </div>
                </Link>
              ),
            )}
          </div>
        </div>
      </section>

      {/* ─── CTA Banner ─── */}
      <section className="bg-gradient-to-r from-[#085A92] to-[#0A6FB3] py-20">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-white">
          <h2
            className="text-3xl md:text-4xl font-bold"
            style={headingFont}
          >
            Ready to Explore?
          </h2>
          <p className="mt-4 text-lg text-white/90 tracking-wide">
            Let us craft your perfect South African journey
          </p>
          <Link
            to="/book"
            className="mt-8 inline-block bg-white text-[#0A6FB3] px-10 py-4 rounded-full font-semibold hover:bg-[#E8F4FC] transition shadow-lg text-lg"
          >
            Book Your Tour
          </Link>
        </div>
      </section>
    </div>
  );
}
