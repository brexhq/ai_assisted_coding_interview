import { gql } from "@apollo/client";

export const GET_LATEST_MESSAGES = gql`
  query GetLatestMessages($limit: Int) {
    latestMessages(limit: $limit) {
      id
      content
      authors {
        id
        name
        age
      }
      createdAt
    }
  }
`;

export const CREATE_MESSAGE = gql`
  mutation CreateMessage($authors: [String!]) {
    createMessage(authors: $authors) {
      id
      content
      authors {
        id
        name
        age
      }
      createdAt
    }
  }
`;

export const DELETE_MESSAGE = gql`
  mutation DeleteMessage($id: ID!) {
    deleteMessage(id: $id)
  }
`;

export const GET_MESSAGES = gql`
  query GetMessages($author: String) {
    messages(author: $author) {
      id
      content
      authors {
        id
        name
        age
      }
      createdAt
    }
  }
`;

export const GET_AUTHORS = gql`
  query GetAuthors {
    authors {
      id
      name
      age
    }
  }
`;
