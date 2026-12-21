Feature: 購物車折扣
  Rule: 滿額折扣
    Background:
      Given 一個空的購物車

    @smoke
    Scenario Outline: 依金額給折扣
      Given 購物車有總額 <total> 元的商品
      When 結帳
      Then 應付金額為 <pay> 元

      Examples:
        | total | pay |
        | 999   | 999 |
        | 1000  | 900 |

    Scenario: 批次加入商品
      When 加入以下商品
        | name | price |
        | A    | 600   |
        | B    | 500   |
      And 結帳
      Then 應付金額為 990 元
