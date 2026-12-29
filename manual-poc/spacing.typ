// Apply after the book template, which sets its own body size.
#set text(size: 11.5pt)
#set par(leading: 0.72em, spacing: 1.05em)
#show list.where(tight: true): it => list(..it.children, tight: false, spacing: 10pt)
#show enum.where(tight: true): it => enum(..it.children, tight: false, spacing: 10pt)
