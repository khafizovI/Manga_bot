export const mangaList = [
  {
    id: 1,
    title: "Demon Slayer",
    cover: "https://images.unsplash.com/photo-1578632767115-351597cf2477?w=400&h=600&fit=crop",
    description: "Tanjiro Kamado is a kind-hearted boy who becomes a demon slayer after his family is slaughtered and his sister Nezuko is turned into a demon.",
    genre: ["Action", "Supernatural"],
    year: 2016,
    status: "Ongoing",
    translator: "MangaTranslators Team",
    chapters: 205,
    rating: 4.8
  },
  {
    id: 2,
    title: "One Piece",
    cover: "https://images.unsplash.com/photo-1607604276583-eef5d076aa5f?w=400&h=600&fit=crop",
    description: "Monkey D. Luffy and his pirate crew explore the Grand Line in search of the world's ultimate treasure to become the next Pirate King.",
    genre: ["Adventure", "Comedy", "Action"],
    year: 1997,
    status: "Ongoing",
    translator: "Viz Media",
    chapters: 1095,
    rating: 4.9
  },
  {
    id: 3,
    title: "Attack on Titan",
    cover: "https://images.unsplash.com/photo-1579546929518-9e396f3cc809?w=400&h=600&fit=crop",
    description: "Humanity fights for survival against the Titans, giant humanoid creatures that devour humans seemingly without reason.",
    genre: ["Action", "Drama", "Horror"],
    year: 2009,
    status: "Completed",
    translator: "Kodansha Comics",
    chapters: 139,
    rating: 4.7
  },
  {
    id: 4,
    title: "My Hero Academia",
    cover: "https://images.unsplash.com/photo-1608889476561-6242cfdbf622?w=400&h=600&fit=crop",
    description: "In a world where most people have superpowers, Izuku Midoriya dreams of becoming a hero despite being born without a Quirk.",
    genre: ["Action", "School", "Superhero"],
    year: 2014,
    status: "Ongoing",
    translator: "Viz Media",
    chapters: 410,
    rating: 4.6
  },
  {
    id: 5,
    title: "Jujutsu Kaisen",
    cover: "https://images.unsplash.com/photo-1606092195730-5d7b9af1efc5?w=400&h=600&fit=crop",
    description: "Yuji Itadori joins his school's Occult Club and finds himself thrown into the world of Curses and Jujutsu Sorcerers.",
    genre: ["Action", "Supernatural", "Horror"],
    year: 2018,
    status: "Ongoing",
    translator: "Viz Media",
    chapters: 250,
    rating: 4.8
  },
  {
    id: 6,
    title: "Spy x Family",
    cover: "https://images.unsplash.com/photo-1611605698335-8b1569810432?w=400&h=600&fit=crop",
    description: "A spy on an undercover mission forms a makeshift family with an assassin and a telepath, unaware of each other's true identities.",
    genre: ["Action", "Comedy", "Slice of Life"],
    year: 2019,
    status: "Ongoing",
    translator: "Viz Media",
    chapters: 90,
    rating: 4.9
  },
  {
    id: 7,
    title: "Chainsaw Man",
    cover: "https://images.unsplash.com/photo-1608889476561-6242cfdbf622?w=400&h=600&fit=crop",
    description: "Denji merges with his pet devil-dog and becomes Chainsaw Man, a devil hunter with chainsaws for arms and head.",
    genre: ["Action", "Horror", "Comedy"],
    year: 2018,
    status: "Ongoing",
    translator: "Viz Media",
    chapters: 150,
    rating: 4.7
  },
  {
    id: 8,
    title: "Tokyo Ghoul",
    cover: "https://images.unsplash.com/photo-1578632767115-351597cf2477?w=400&h=600&fit=crop",
    description: "Ken Kaneki becomes a half-ghoul after a date gone wrong and must navigate the dangerous world of ghouls and humans.",
    genre: ["Action", "Horror", "Drama"],
    year: 2011,
    status: "Completed",
    translator: "Viz Media",
    chapters: 143,
    rating: 4.5
  }
]

export const genres = [
  "Action", "Adventure", "Comedy", "Drama", "Fantasy", 
  "Horror", "Romance", "Sci-Fi", "Slice of Life", "Supernatural"
]

export const getMangaById = (id) => {
  return mangaList.find(manga => manga.id === parseInt(id))
}

export const searchManga = (query, filters = {}) => {
  let results = mangaList

  // Text search
  if (query) {
    const lowerQuery = query.toLowerCase()
    results = results.filter(manga => 
      manga.title.toLowerCase().includes(lowerQuery) ||
      manga.description.toLowerCase().includes(lowerQuery)
    )
  }

  // Genre filter
  if (filters.genre && filters.genre !== 'All') {
    results = results.filter(manga => manga.genre.includes(filters.genre))
  }

  // Year filter
  if (filters.year) {
    results = results.filter(manga => manga.year === parseInt(filters.year))
  }

  // Status filter
  if (filters.status && filters.status !== 'All') {
    results = results.filter(manga => manga.status === filters.status)
  }

  return results
}

