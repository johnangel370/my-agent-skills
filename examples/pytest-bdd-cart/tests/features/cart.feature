Feature: 購物車折扣
  Rule: 滿 1000 元打九折
    Background:
      Given 一個空的購物車

    @smoke
    Scenario Outline: 依總額計算應付金額
      Given 購物車有總額 <total> 元的商品
      When 結帳
      Then 應付金額為 <pay> 元

      Examples:
        | total | pay  |
        | 800   | 800  |
        | 1500  | 1350 |

    Scenario: 多件商品合計達到門檻也打折
      Given 購物車有以下商品
        | name | price |
        | A    | 600   |
        | B    | 500   |
      When 結帳
      Then 應付金額為 990 元
