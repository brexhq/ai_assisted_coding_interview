import { gql } from "@apollo/client";

export const GET_LATEST_MESSAGES = gql`
  query GetLatestMessages($limit: Int) {
    latestMessages(limit: $limit) {
      id
      content
      createdAt
    }
  }
`;

export const CREATE_MESSAGE = gql`
  mutation CreateMessage {
    createMessage {
      id
      content
      createdAt
    }
  }
`;

export const GET_USERS = gql`
  query GetUsers {
    users {
      id
      name
      email
      balance
      currency
      createdAt
    }
  }
`;

export const GET_USER = gql`
  query GetUser($id: ID!) {
    user(id: $id) {
      id
      name
      email
      balance
      currency
      createdAt
    }
  }
`;

export const GET_TRANSACTIONS = gql`
  query GetTransactions($userId: ID!) {
    transactions(userId: $userId) {
      id
      senderId
      receiverId
      amount
      senderCurrency
      receiverCurrency
      convertedAmount
      status
      createdAt
      sender {
        id
        name
      }
      receiver {
        id
        name
      }
    }
  }
`;

export const GET_EXCHANGE_RATE = gql`
  query GetExchangeRate($fromCurrency: String!, $toCurrency: String!) {
    exchangeRate(fromCurrency: $fromCurrency, toCurrency: $toCurrency) {
      fromCurrency
      toCurrency
      rate
    }
  }
`;

export const SEND_MONEY = gql`
  mutation SendMoney($senderId: ID!, $receiverId: ID!, $amount: Float!) {
    sendMoney(senderId: $senderId, receiverId: $receiverId, amount: $amount) {
      success
      message
      transaction {
        id
        amount
        status
        createdAt
      }
    }
  }
`; 