import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

def get_user_recommendations(user_id, ratings_file, movies_file, n=5):
    """
    Generates personalized movie recommendations using user-based collaborative filtering.
    """
    # Load ratings and movies
    ratings = pd.read_csv(ratings_file)
    movies = pd.read_csv(movies_file)

    # Create a user-item matrix
    user_movie_matrix = ratings.pivot_table(index='user_id', columns='movie_id', values='rating').fillna(0)

    # Compute cosine similarity between users
    user_similarity = cosine_similarity(user_movie_matrix)
    sim_df = pd.DataFrame(user_similarity, index=user_movie_matrix.index, columns=user_movie_matrix.index)

    # Get top similar users (excluding the user itself)
    similar_users = sim_df.loc[user_id].drop(index=user_id).sort_values(ascending=False).head(10).index

    # Get movies rated by similar users
    similar_users_ratings = ratings[ratings['user_id'].isin(similar_users)]

    # Filter out movies already rated by the target user
    user_movies = set(ratings[ratings['user_id'] == user_id]['movie_id'])
    unseen_movies = similar_users_ratings[~similar_users_ratings['movie_id'].isin(user_movies)]

    # Calculate average ratings for unseen movies
    top_unseen = (
        unseen_movies.groupby('movie_id')['rating']
        .mean()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
    )

    # Map movie details
    recommended_movies = []
    for _, row in top_unseen.iterrows():
        movie_id = row['movie_id']
        avg_rating = row['rating']
        movie = movies[movies['movie_id'] == movie_id].iloc[0]

        recommended_movies.append({
            'Title': movie['Title'],
            'Year': movie['Year'],
            'Image URL': movie['Image URL'],
            'IMDb Rating': movie['IMDb Rating'],
            'Platform URL': movie['Platform URL'],
            'Predicted Rating': round(avg_rating, 2)
        })

    return recommended_movies
